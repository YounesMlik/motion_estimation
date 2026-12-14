
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;
USE ieee.numeric_std.ALL;

ENTITY raster_position IS
    GENERIC (
        G_LINE_WIDTH : POSITIVE := 640;
        G_NUM_ROW : POSITIVE := 480;
        G_ADDR_WIDTH : POSITIVE := 19
    );
    PORT (
        i_clk : IN STD_ULOGIC;
        i_resetn : IN STD_ULOGIC;

        -- Accepted input pixel
        i_valid : IN STD_ULOGIC;
        i_sof : IN STD_ULOGIC;

        -- Current pixel address
        o_addr : OUT unsigned(G_ADDR_WIDTH - 1 DOWNTO 0)
    );
END ENTITY;

ARCHITECTURE rtl OF raster_position IS

    CONSTANT C_FRAME_SIZE : POSITIVE := G_LINE_WIDTH * G_NUM_ROW;

    SIGNAL position : NATURAL RANGE 0 TO C_FRAME_SIZE - 1 := 0;

BEGIN

    ASSERT 2 ** G_ADDR_WIDTH >= C_FRAME_SIZE
    REPORT "G_ADDR_WIDTH is insufficient for frame size"
        SEVERITY failure;

    PROCESS (i_clk)
    BEGIN
        IF rising_edge(i_clk) THEN
            IF i_resetn = '0' THEN
                position <= 0;

            ELSIF i_valid = '1' THEN

                IF i_sof = '1' THEN
                    -- First pixel of a new frame.
                    IF C_FRAME_SIZE = 1 THEN
                        position <= 0;
                    ELSE
                        position <= 1;
                    END IF;

                ELSIF position = C_FRAME_SIZE - 1 THEN
                    position <= 0;

                ELSE
                    position <= position + 1;
                END IF;

            END IF;
        END IF;
    END PROCESS;

    -- SOF pixel itself uses address zero.
    -- The counter stores the address of the next pixel.
    PROCESS (ALL)
    BEGIN
        IF i_valid = '1' AND i_sof = '1' THEN
            o_addr <= (OTHERS => '0');
        ELSE
            o_addr <= to_unsigned(position, G_ADDR_WIDTH);
        END IF;
    END PROCESS;

END ARCHITECTURE;