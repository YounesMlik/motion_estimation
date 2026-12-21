library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity background_memory is
    generic (G_PIXEL_WIDTH : positive; G_DEPTH : positive; G_ADDR_WIDTH : positive);
    port (
        i_clk : in std_ulogic;
        i_read_en : in std_ulogic;
        i_read_addr : in unsigned(G_ADDR_WIDTH-1 downto 0);
        o_read_pixel : out std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
        i_write_en : in std_ulogic;
        i_write_addr : in unsigned(G_ADDR_WIDTH-1 downto 0);
        i_write_pixel : in std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0)
    );
end entity;

architecture rtl of background_memory is
    type memory_t is array (0 to G_DEPTH-1) of std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
    signal memory : memory_t;
begin
    process(i_clk)
    begin
        if rising_edge(i_clk) then
            if i_read_en = '1' then
                o_read_pixel <= memory(to_integer(i_read_addr));
            end if;
            if i_write_en = '1' then
                memory(to_integer(i_write_addr)) <= i_write_pixel;
            end if;
        end if;
    end process;
end architecture;
