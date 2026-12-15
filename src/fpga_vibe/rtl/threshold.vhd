LIBRARY ieee;
USE ieee.std_logic_1164.ALL;
USE ieee.numeric_std.ALL;

ENTITY threshold IS
    GENERIC (
        G_PIXEL_WIDTH : POSITIVE := 8;
        G_THRESHOLD : NATURAL := 20
    );
    PORT (
        i_valid : IN STD_ULOGIC;
        i_difference : IN STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

        o_motion : OUT STD_ULOGIC
    );
END ENTITY;

ARCHITECTURE rtl OF threshold IS
BEGIN
    o_motion <= '1' WHEN i_valid = '1' AND
        unsigned(i_difference) > G_THRESHOLD
        ELSE
        '0';

END ARCHITECTURE;