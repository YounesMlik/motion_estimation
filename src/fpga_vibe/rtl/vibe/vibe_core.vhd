library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use work.math_pkg.all;

entity vibe_core is
    generic (
        G_PIXEL_WIDTH : positive := 8;
        G_LINE_WIDTH : positive := 640;
        G_NUM_ROW : positive := 480;
        G_RADIUS : positive := 20;
        G_SUBSAMPLING_FACTOR : positive := 16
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

architecture rtl of vibe_core is
    constant C_DEPTH : positive := G_LINE_WIDTH*G_NUM_ROW;
    subtype address_t is unsigned(clog2(C_DEPTH)-1 downto 0);
    subtype pixel_t is std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
    type response_t is record
        pixel : pixel_t;
        addr : address_t;
        x : natural range 0 to G_LINE_WIDTH-1;
        y : natural range 0 to G_NUM_ROW-1;
        sof, eol, eof : std_ulogic;
    end record;
    signal response : response_t;
    signal x : natural range 0 to G_LINE_WIDTH-1;
    signal y : natural range 0 to G_NUM_ROW-1;
    signal addr, write_addr, update_addr : address_t;
    signal eof, initialized, response_valid, frame_pending : std_ulogic;
    signal input_fire, request_fire, response_fire, output_ready : std_ulogic;
    signal write_en, update_en, motion : std_ulogic;
    signal old_pixel, difference, write_pixel, update_pixel : pixel_t;
begin
    output_ready <= not m_axis_gray8_tvalid or m_axis_gray8_tready;
    s_axis_gray8_tready <= i_aresetn and not frame_pending and output_ready
        when initialized = '0' else
        i_aresetn and not frame_pending and (not response_valid or output_ready);
    input_fire <= s_axis_gray8_tvalid and s_axis_gray8_tready;
    request_fire <= input_fire and initialized;
    response_fire <= response_valid and output_ready and i_aresetn;

    u_raster : entity work.raster_counter
        generic map(G_LINE_WIDTH, G_NUM_ROW)
        port map(i_clk, i_aresetn, input_fire, s_axis_gray8_tuser, x, y, addr, eof);

    write_en <= input_fire when initialized = '0' else update_en;
    write_addr <= addr when initialized = '0' else update_addr;
    write_pixel <= s_axis_gray8_tdata when initialized = '0' else update_pixel;

    u_memory : entity work.background_memory
        generic map(G_PIXEL_WIDTH, C_DEPTH, address_t'length)
        port map(i_clk, request_fire, addr, old_pixel, write_en, write_addr, write_pixel);

    u_difference : entity work.frame_differencing
        generic map(G_PIXEL_WIDTH => G_PIXEL_WIDTH)
        port map(i_valid => response_valid, i_old_pixel => old_pixel,
                 i_new_pixel => response.pixel, o_difference => difference);

    u_threshold : entity work.threshold
        generic map(G_PIXEL_WIDTH => G_PIXEL_WIDTH, G_THRESHOLD => G_RADIUS-1)
        port map(i_valid => response_valid, i_difference => difference, o_motion => motion);

    u_update : entity work.background_update
        generic map(G_PIXEL_WIDTH, G_LINE_WIDTH, G_NUM_ROW, G_SUBSAMPLING_FACTOR)
        port map(i_clk, i_aresetn, request_fire, response_fire, response.pixel,
                 motion, response.x, response.y, response.addr, response.eof,
                 update_en, update_addr, update_pixel);

    process(i_clk)
    begin
        if rising_edge(i_clk) then
            if i_aresetn = '0' then
                initialized <= '0'; response_valid <= '0'; frame_pending <= '0';
                m_axis_gray8_tvalid <= '0';
                m_axis_gray8_tdata <= (others => '0');
                m_axis_gray8_tuser <= '0'; m_axis_gray8_tlast <= '0';
            else
                if input_fire = '1' then
                    assert (s_axis_gray8_tlast = '1') = (x = G_LINE_WIDTH-1)
                        report "Unexpected EOL" severity failure;
                    if initialized = '0' and eof = '1' then initialized <= '1'; end if;
                end if;
                if request_fire = '1' then
                    response <= (s_axis_gray8_tdata, addr, x, y,
                                 s_axis_gray8_tuser, s_axis_gray8_tlast, eof);
                    response_valid <= '1';
                    if eof = '1' then frame_pending <= '1'; end if;
                elsif response_fire = '1' then
                    response_valid <= '0';
                end if;
                if response_fire = '1' and response.eof = '1' then frame_pending <= '0'; end if;
                if output_ready = '1' then
                    if initialized = '0' then
                        m_axis_gray8_tvalid <= input_fire;
                        if input_fire = '1' then
                            m_axis_gray8_tdata <= (others => '0');
                            m_axis_gray8_tuser <= s_axis_gray8_tuser;
                            m_axis_gray8_tlast <= s_axis_gray8_tlast;
                        end if;
                    else
                        m_axis_gray8_tvalid <= response_valid;
                        if response_valid = '1' then
                            m_axis_gray8_tdata <= (others => motion);
                            m_axis_gray8_tuser <= response.sof;
                            m_axis_gray8_tlast <= response.eol;
                        end if;
                    end if;
                end if;
            end if;
        end if;
    end process;
end architecture;
