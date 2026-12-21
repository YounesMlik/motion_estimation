library ieee;
use ieee.std_logic_1164.all;

entity binary_median_filter is
    generic (
        G_PIXEL_WIDTH : positive := 8;
        G_LINE_WIDTH : positive := 640;
        G_NUM_ROW : positive := 480
    );
    port (
        i_clk, i_aresetn : in std_ulogic;
        s_axis_gray8_tvalid : in std_ulogic;
        s_axis_gray8_tready : out std_ulogic;
        s_axis_gray8_tdata : in std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
        s_axis_gray8_tuser, s_axis_gray8_tlast : in std_ulogic;
        m_axis_gray8_tvalid : out std_ulogic;
        m_axis_gray8_tready : in std_ulogic;
        m_axis_gray8_tdata : out std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
        m_axis_gray8_tuser, m_axis_gray8_tlast : out std_ulogic
    );
end entity;

architecture rtl of binary_median_filter is
    constant C_DELAY : positive := G_LINE_WIDTH + 1;
    constant C_SIZE : positive := G_LINE_WIDTH * G_NUM_ROW;
    -- Index zero is the newest sample; center is C_DELAY.
    signal history : std_ulogic_vector(0 to 2*C_DELAY);
    signal step : natural range 0 to C_SIZE+C_DELAY-1;
    signal x : natural range 0 to G_LINE_WIDTH-1;
    signal y : natural range 0 to G_NUM_ROW-1;
    signal output_ready, advance : std_ulogic;
begin
    output_ready <= not m_axis_gray8_tvalid or m_axis_gray8_tready;
    s_axis_gray8_tready <= i_aresetn and output_ready when step < C_SIZE else '0';
    advance <= i_aresetn and output_ready when step >= C_SIZE else
               s_axis_gray8_tvalid and s_axis_gray8_tready;

    process(i_clk)
        variable h : std_ulogic_vector(history'range);
        variable count : natural range 0 to 9;
        variable dy, dx : integer range -1 to 1;
    begin
        if rising_edge(i_clk) then
            if i_aresetn = '0' then
                step <= 0;
                x <= 0; y <= 0;
                m_axis_gray8_tvalid <= '0';
                m_axis_gray8_tdata <= (others => '0');
                m_axis_gray8_tuser <= '0'; m_axis_gray8_tlast <= '0';
            else
                if output_ready = '1' then
                    m_axis_gray8_tvalid <= '0';
                end if;
                if advance = '1' then
                    h(1 to 2*C_DELAY) := history(0 to 2*C_DELAY-1);
                    h(0) := '0';
                    if step < C_SIZE then
                        h(0) := s_axis_gray8_tdata(0);
                        assert (s_axis_gray8_tuser = '1') = (step = 0)
                            report "Unexpected median input SOF" severity failure;
                        assert (s_axis_gray8_tlast = '1') = (step mod G_LINE_WIDTH = G_LINE_WIDTH-1)
                            report "Unexpected median input EOL" severity failure;
                    end if;
                    history <= h;
                    if step >= C_DELAY then
                        count := 0;
                        for r in -1 to 1 loop
                            for c in -1 to 1 loop
                                dy := r; dx := c;
                                -- Clamp at the image boundary (3x3 reflect).
                                if (y = 0 and r = -1) or (y = G_NUM_ROW-1 and r = 1) then dy := 0; end if;
                                if (x = 0 and c = -1) or (x = G_LINE_WIDTH-1 and c = 1) then dx := 0; end if;
                                if h(C_DELAY-dy*G_LINE_WIDTH-dx) = '1' then
                                    count := count + 1;
                                end if;
                            end loop;
                        end loop;
                        m_axis_gray8_tvalid <= '1';
                        m_axis_gray8_tdata <= (others => '1') when count >= 5 else (others => '0');
                        m_axis_gray8_tuser <= '1' when x = 0 and y = 0 else '0';
                        m_axis_gray8_tlast <= '1' when x = G_LINE_WIDTH-1 else '0';
                        if x = G_LINE_WIDTH-1 then
                            x <= 0;
                            if y = G_NUM_ROW-1 then y <= 0; else y <= y+1; end if;
                        else x <= x+1; end if;
                    end if;
                    if step = C_SIZE+C_DELAY-1 then step <= 0; else step <= step+1; end if;
                end if;
            end if;
        end if;
    end process;
end architecture;
