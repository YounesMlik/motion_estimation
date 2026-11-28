LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

ENTITY input_conditioner IS
    GENERIC (
        STABLE_CYCLES : POSITIVE
    );
    PORT (
        clk : IN STD_ULOGIC;
        rst : IN STD_ULOGIC;

        input : IN STD_ULOGIC;
        stable_output : OUT STD_ULOGIC;
        rising_event : OUT STD_ULOGIC;
        falling_event : OUT STD_ULOGIC
    );
END ENTITY;

ARCHITECTURE rtl OF input_conditioner IS

    TYPE counter_t IS RANGE 0 TO STABLE_CYCLES - 1;

    SIGNAL sync_1 : STD_ULOGIC;
    SIGNAL sync_2 : STD_ULOGIC;
    SIGNAL stable_level : STD_ULOGIC;
    SIGNAL counter : counter_t;
    SIGNAL rising : STD_ULOGIC;
    SIGNAL falling : STD_ULOGIC;

BEGIN

    PROCESS (clk, rst)
    BEGIN
        IF rst = '1' THEN
            sync_1 <= '0';
            sync_2 <= '0';
            stable_level <= '0';
            counter <= 0;
            rising <= '0';
            falling <= '0';

        ELSIF rising_edge(clk) THEN
            sync_1 <= input;
            sync_2 <= sync_1;

            rising <= '0';
            falling <= '0';

            IF sync_2 /= stable_level THEN
                IF counter = STABLE_CYCLES - 1 THEN
                    stable_level <= sync_2;
                    counter <= 0;

                    IF sync_2 = '1' THEN
                        rising <= '1';
                    ELSE
                        falling <= '1';
                    END IF;
                ELSE
                    counter <= counter + 1;
                END IF;
            ELSE
                counter <= 0;
            END IF;
        END IF;
    END PROCESS;

    stable_output <= stable_level;
    rising_event <= rising;
    falling_event <= falling;

END ARCHITECTURE;