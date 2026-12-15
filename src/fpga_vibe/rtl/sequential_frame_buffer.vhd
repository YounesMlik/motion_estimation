LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

ENTITY sequential_frame_buffer IS
    GENERIC (
        G_PIXEL_WIDTH : POSITIVE := 8;
        G_LINE_WIDTH : POSITIVE := 640;
        G_NUM_ROW : POSITIVE := 480
    );
    PORT (
        i_clk : IN STD_ULOGIC;
        i_resetn : IN STD_ULOGIC;

        -- Request interface
        i_valid : IN STD_ULOGIC;
        o_ready : OUT STD_ULOGIC;
        i_sof : IN STD_ULOGIC;
        i_pixel : IN STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

        -- Response interface
        o_valid : OUT STD_ULOGIC;
        i_ready : IN STD_ULOGIC;
        o_old_pixel : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
        o_new_pixel : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
        o_has_previous : OUT STD_ULOGIC
    );
END ENTITY;

ARCHITECTURE rtl OF sequential_frame_buffer IS

    CONSTANT C_FRAME_SIZE : POSITIVE := G_LINE_WIDTH * G_NUM_ROW;

    TYPE memory_t IS ARRAY (0 TO C_FRAME_SIZE - 1) OF
    STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

BEGIN

    o_ready <= NOT o_valid OR i_ready;

    PROCESS (i_clk)
        VARIABLE memory : memory_t;
        VARIABLE position : NATURAL RANGE 0 TO C_FRAME_SIZE - 1;
        VARIABLE frame_initialized : STD_ULOGIC;
    BEGIN
        IF rising_edge(i_clk) THEN

            IF i_resetn = '0' THEN
                position := 0;
                frame_initialized := '0';

                o_valid <= '0';
                o_has_previous <= '0';

            ELSIF o_ready = '1' THEN

                o_valid <= i_valid;

                IF i_valid = '1' THEN

                    IF i_sof = '1' THEN
                        position := 0;
                    END IF;

                    -- Read before write.
                    o_old_pixel <= memory(position);
                    memory(position) := i_pixel;
                    o_new_pixel <= i_pixel;

                    o_has_previous <= frame_initialized;

                    IF position = C_FRAME_SIZE - 1 THEN
                        position := 0;
                        frame_initialized := '1';
                    ELSE
                        position := position + 1;
                    END IF;

                END IF;

            END IF;

        END IF;
    END PROCESS;

END ARCHITECTURE;