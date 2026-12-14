
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;
USE ieee.numeric_std.ALL;

ENTITY frame_pixel_buffer IS
    GENERIC (
        G_PIXEL_WIDTH : POSITIVE := 8;
        G_DEPTH : POSITIVE := 640 * 480;
        G_ADDR_WIDTH : POSITIVE := 19
    );
    PORT (
        i_clk : IN STD_ULOGIC;
        i_resetn : IN STD_ULOGIC;

        -- Request interface
        i_valid : IN STD_ULOGIC;
        o_ready : OUT STD_ULOGIC;
        i_addr : IN unsigned(G_ADDR_WIDTH - 1 DOWNTO 0);
        i_pixel : IN STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

        -- Response interface
        o_valid : OUT STD_ULOGIC;
        i_ready : IN STD_ULOGIC;
        o_old_pixel : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
        o_new_pixel : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0)
    );
END ENTITY;

ARCHITECTURE rtl OF frame_pixel_buffer IS

    TYPE memory_t IS ARRAY (0 TO G_DEPTH - 1) OF
    STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

    SIGNAL memory : memory_t;

    SIGNAL response_valid : STD_ULOGIC := '0';

    SIGNAL old_pixel : STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
    SIGNAL new_pixel : STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

    SIGNAL request_ready : STD_ULOGIC;

BEGIN

    -- Accept a request if the response register is empty
    -- or its current response is being consumed.
    request_ready <= NOT response_valid OR i_ready;

    o_ready <= request_ready;

    o_valid <= response_valid;
    o_old_pixel <= old_pixel;
    o_new_pixel <= new_pixel;

    PROCESS (i_clk)
        VARIABLE address : NATURAL RANGE 0 TO G_DEPTH - 1;
    BEGIN
        IF rising_edge(i_clk) THEN

            IF i_resetn = '0' THEN
                response_valid <= '0';

            ELSIF request_ready = '1' THEN

                response_valid <= i_valid;

                IF i_valid = '1' THEN

                    address := to_integer(i_addr);

                    -- Read old pixel before writing new pixel.
                    old_pixel <= memory(address);

                    -- Store current pixel.
                    memory(address) <= i_pixel;

                    -- Register current pixel.
                    new_pixel <= i_pixel;

                END IF;

            END IF;

        END IF;
    END PROCESS;

END ARCHITECTURE;