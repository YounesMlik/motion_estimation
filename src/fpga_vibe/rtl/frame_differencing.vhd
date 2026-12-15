
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;
USE ieee.numeric_std.ALL;

ENTITY frame_differencing IS
    GENERIC (
        G_PIXEL_WIDTH : POSITIVE := 8
    );
    PORT (
        i_valid : IN STD_ULOGIC;
        i_old_pixel : IN STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
        i_new_pixel : IN STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

        o_difference : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0)
    );
END ENTITY;

ARCHITECTURE rtl OF frame_differencing IS
BEGIN
    PROCESS (ALL)
    BEGIN
        IF i_valid = '1' THEN
            IF unsigned(i_new_pixel) >= unsigned(i_old_pixel) THEN
                o_difference <= STD_LOGIC_VECTOR(
                    unsigned(i_new_pixel) - unsigned(i_old_pixel));
            ELSE
                o_difference <= STD_LOGIC_VECTOR(
                    unsigned(i_old_pixel) - unsigned(i_new_pixel));
            END IF;
        ELSE
            o_difference <= (OTHERS => '0');
        END IF;

    END PROCESS;

END ARCHITECTURE;