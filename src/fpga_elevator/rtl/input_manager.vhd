LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

USE work.elevator_pkg.ALL;

ENTITY input_manager IS
    GENERIC (
        STABLE_CYCLES : POSITIVE := DEBOUNCE_STABLE_CYCLES
    );
    PORT (
        clk : IN STD_ULOGIC;
        rst : IN STD_ULOGIC;

        hall_up_raw : IN floor_requests_t;
        hall_down_raw : IN floor_requests_t;
        cabin_raw : IN floor_requests_t;

        hall_up_events : OUT floor_requests_t;
        hall_down_events : OUT floor_requests_t;
        cabin_events : OUT floor_requests_t
    );
END ENTITY;

ARCHITECTURE structural OF input_manager IS

BEGIN

    GEN_HALL_UP : FOR floor IN floor_index_t GENERATE

        CONDITIONER : ENTITY work.button_conditioner
            GENERIC MAP(
                STABLE_CYCLES => STABLE_CYCLES
            )
            PORT MAP(
                clk => clk,
                rst => rst,
                input => hall_up_raw(floor),
                stable_output => OPEN,
                rising_event => hall_up_events(floor),
                falling_event => OPEN
            );

    END GENERATE;

    GEN_HALL_DOWN : FOR floor IN floor_index_t GENERATE

        CONDITIONER : ENTITY work.button_conditioner
            GENERIC MAP(
                STABLE_CYCLES => STABLE_CYCLES
            )
            PORT MAP(
                clk => clk,
                rst => rst,
                input => hall_down_raw(floor),
                stable_output => OPEN,
                rising_event => hall_down_events(floor),
                falling_event => OPEN
            );

    END GENERATE;

    GEN_CABIN : FOR floor IN floor_index_t GENERATE

        CONDITIONER : ENTITY work.button_conditioner
            GENERIC MAP(
                STABLE_CYCLES => STABLE_CYCLES
            )
            PORT MAP(
                clk => clk,
                rst => rst,
                input => cabin_raw(floor),
                stable_output => OPEN,
                rising_event => cabin_events(floor),
                falling_event => OPEN
            );

    END GENERATE;

END ARCHITECTURE;