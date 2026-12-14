LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

PACKAGE math_pkg IS
    FUNCTION clog2(n : POSITIVE) RETURN POSITIVE;
END PACKAGE;

PACKAGE BODY math_pkg IS

    FUNCTION clog2(n : POSITIVE) RETURN POSITIVE IS
        VARIABLE v : NATURAL := n - 1;
        VARIABLE r : NATURAL := 0;
    BEGIN
        WHILE v > 0 LOOP
            v := v / 2;
            r := r + 1;
        END LOOP;

        IF r = 0 THEN
            RETURN 1;
        END IF;

        RETURN r;
    END FUNCTION;

END PACKAGE BODY;