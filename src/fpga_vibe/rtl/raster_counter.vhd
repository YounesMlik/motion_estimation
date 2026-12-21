library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use work.math_pkg.all;

entity raster_counter is
    generic (G_LINE_WIDTH : positive; G_NUM_ROW : positive);
    port (
        i_clk, i_resetn, i_valid, i_sof : in std_ulogic;
        o_x : out natural range 0 to G_LINE_WIDTH-1;
        o_y : out natural range 0 to G_NUM_ROW-1;
        o_addr : out unsigned(clog2(G_LINE_WIDTH*G_NUM_ROW)-1 downto 0);
        o_eof : out std_ulogic
    );
end entity;

architecture rtl of raster_counter is
    signal x : natural range 0 to G_LINE_WIDTH-1;
    signal y : natural range 0 to G_NUM_ROW-1;
    signal addr : natural range 0 to G_LINE_WIDTH*G_NUM_ROW-1;
begin
    o_x <= 0 when i_sof = '1' else x;
    o_y <= 0 when i_sof = '1' else y;
    o_addr <= (others => '0') when i_sof = '1' else to_unsigned(addr, o_addr'length);
    o_eof <= '1' when o_x = G_LINE_WIDTH-1 and o_y = G_NUM_ROW-1 else '0';
    process(i_clk)
    begin
        if rising_edge(i_clk) then
            if i_resetn = '0' then
                x <= 0; y <= 0; addr <= 0;
            elsif i_valid = '1' then
                assert (i_sof = '1') = (addr = 0) report "Unexpected SOF" severity failure;
                if o_eof = '1' then
                    x <= 0; y <= 0; addr <= 0;
                else
                    addr <= to_integer(o_addr)+1;
                    if o_x = G_LINE_WIDTH-1 then
                        x <= 0; y <= o_y+1;
                    else
                        x <= o_x+1; y <= o_y;
                    end if;
                end if;
            end if;
        end if;
    end process;
end architecture;
