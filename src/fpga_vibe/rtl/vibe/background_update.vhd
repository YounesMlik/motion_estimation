library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use work.math_pkg.all;

entity background_update is
    generic (
        G_PIXEL_WIDTH : positive;
        G_LINE_WIDTH : positive;
        G_NUM_ROW : positive;
        G_SUBSAMPLING_FACTOR : positive := 16
    );
    port (
        i_clk, i_resetn : in std_ulogic;
        -- Accepted classification request: prefetch delayed update.
        i_request : in std_ulogic;
        -- Accepted classification response.
        i_valid : in std_ulogic;
        i_pixel : in std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
        i_motion : in std_ulogic;
        i_x : in natural range 0 to G_LINE_WIDTH-1;
        i_y : in natural range 0 to G_NUM_ROW-1;
        i_addr : in unsigned(clog2(G_LINE_WIDTH*G_NUM_ROW)-1 downto 0);
        i_eof : in std_ulogic;
        o_write_en : out std_ulogic;
        o_write_addr : out unsigned(clog2(G_LINE_WIDTH*G_NUM_ROW)-1 downto 0);
        o_write_pixel : out std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0)
    );
end entity;

architecture rtl of background_update is
    constant C_RING_SIZE : positive := G_LINE_WIDTH+2;
    subtype entry_t is std_ulogic_vector(G_PIXEL_WIDTH downto 0);
    type delay_memory_t is array (0 to C_RING_SIZE-1) of entry_t;
    type offsets_t is array (0 to 8) of integer;
    constant C_DX : offsets_t := (-1,0,1,-1,0,1,-1,0,1);
    constant C_DY : offsets_t := (-1,-1,-1,0,0,0,1,1,1);
    constant C_DELTA : offsets_t := (-G_LINE_WIDTH-1,-G_LINE_WIDTH,-G_LINE_WIDTH+1,-1,0,1,G_LINE_WIDTH-1,G_LINE_WIDTH,G_LINE_WIDTH+1);
    signal phase : natural range 0 to G_SUBSAMPLING_FACTOR-1;
    signal neighbor : natural range 0 to 8;
    signal linear_offset : integer range -G_LINE_WIDTH-1 to G_LINE_WIDTH+1;
    signal request_ptr, response_ptr : natural range 0 to C_RING_SIZE-1;
    signal delay_memory : delay_memory_t;
    signal prefetched, previous, current_entry : entry_t;

    function grid_index(x,y : natural) return natural is
        variable result : natural := 0;
        variable xx : natural := x;
        variable yy : natural := y;
    begin
        if G_SUBSAMPLING_FACTOR > 1 then
            for b in 0 to clog2(G_SUBSAMPLING_FACTOR)-1 loop
                if b mod 2 = 0 then
                    result := result + (xx mod 2)*2**b;
                    xx := xx/2;
                else
                    result := result + (yy mod 2)*2**b;
                    yy := yy/2;
                end if;
            end loop;
        end if;
        return result;
    end function;

    function advance(p : natural) return natural is
    begin
        if p = C_RING_SIZE-1 then return 0; else return p+1; end if;
    end function;
begin
    assert G_SUBSAMPLING_FACTOR = 1 or G_SUBSAMPLING_FACTOR = 2**clog2(G_SUBSAMPLING_FACTOR)
        report "Subsampling factor must be a power of two" severity failure;
    linear_offset <= C_DELTA(neighbor);

    process(all)
        variable nx, ny : integer;
        variable eligible : std_ulogic;
        variable delayed : entry_t;
    begin
        nx := i_x + C_DX(neighbor);
        ny := i_y + C_DY(neighbor);
        eligible := '0';
        if i_motion = '0' and grid_index(i_x,i_y) = phase and
            nx >= 0 and nx < G_LINE_WIDTH and ny >= 0 and ny < G_NUM_ROW then
            eligible := '1';
        end if;
        current_entry <= eligible & i_pixel;
        o_write_en <= '0';
        o_write_addr <= i_addr;
        o_write_pixel <= i_pixel;
        if i_valid = '1' and i_resetn = '1' then
            if linear_offset <= 0 then
                if eligible = '1' then
                    o_write_en <= '1';
                    o_write_addr <= to_unsigned(to_integer(i_addr)+linear_offset, i_addr'length);
                end if;
            elsif to_integer(i_addr) >= linear_offset then
                if linear_offset = 1 then delayed := previous; else delayed := prefetched; end if;
                o_write_en <= delayed(G_PIXEL_WIDTH);
                o_write_pixel <= delayed(G_PIXEL_WIDTH-1 downto 0);
            end if;
        end if;
    end process;

    -- RAM has no reset. Warm-up guard prevents stale entries from being used.
    process(i_clk)
        variable read_ptr : integer;
    begin
        if rising_edge(i_clk) then
            if i_request = '1' and linear_offset > 1 then
                read_ptr := request_ptr-linear_offset;
                if read_ptr < 0 then read_ptr := read_ptr+C_RING_SIZE; end if;
                prefetched <= delay_memory(read_ptr);
            end if;
            if i_valid = '1' and linear_offset > 1 then
                delay_memory(response_ptr) <= current_entry;
            end if;
        end if;
    end process;

    process(i_clk)
    begin
        if rising_edge(i_clk) then
            if i_resetn = '0' then
                phase <= 0; neighbor <= 0;
                request_ptr <= 0; response_ptr <= 0;
                previous <= (others => '0');
            else
                if i_request = '1' then request_ptr <= advance(request_ptr); end if;
                if i_valid = '1' then
                    previous <= current_entry;
                    response_ptr <= advance(response_ptr);
                    if i_eof = '1' then
                        request_ptr <= 0; response_ptr <= 0;
                        if phase = G_SUBSAMPLING_FACTOR-1 then
                            phase <= 0;
                            if neighbor = 8 then neighbor <= 0; else neighbor <= neighbor+1; end if;
                        else
                            phase <= phase+1;
                        end if;
                    end if;
                end if;
            end if;
        end if;
    end process;
end architecture;
