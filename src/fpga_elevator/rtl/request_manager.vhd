
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

USE work.elevator_pkg.ALL;

ENTITY request_manager IS
    PORT (
        clk : IN STD_ULOGIC;
        rst : IN STD_ULOGIC;

        hall_up_events : IN floor_requests_t;
        hall_down_events : IN floor_requests_t;
        cabin_events : IN floor_requests_t;

        hall_up_clear : IN floor_requests_t;
        hall_down_clear : IN floor_requests_t;
        cabin_clear : IN floor_requests_t;

        hall_up_requests : OUT floor_requests_t;
        hall_down_requests : OUT floor_requests_t;
        cabin_requests : OUT floor_requests_t
    );
END ENTITY;

ARCHITECTURE rtl OF request_manager IS

    SIGNAL hall_up_reg : floor_requests_t;
    SIGNAL hall_down_reg : floor_requests_t;
    SIGNAL cabin_reg : floor_requests_t;

BEGIN
    PROCESS (clk, rst)

    BEGIN
        IF rst = '1' THEN
            hall_up_reg <= (OTHERS => '0');
            hall_down_reg <= (OTHERS => '0');
            cabin_reg <= (OTHERS => '0');

        ELSIF rising_edge(clk) THEN
            FOR floor IN floor_index_t LOOP
                hall_up_reg(floor) <=
                (hall_up_reg(floor) AND NOT hall_up_clear(floor))
                OR hall_up_events(floor);

                hall_down_reg(floor) <=
                (hall_down_reg(floor) AND NOT hall_down_clear(floor))
                OR hall_down_events(floor);

                cabin_reg(floor) <=
                (cabin_reg(floor) AND NOT cabin_clear(floor))
                OR cabin_events(floor);
            END LOOP;
        END IF;
    END PROCESS;

    hall_up_requests <= hall_up_reg;
    hall_down_requests <= hall_down_reg;
    cabin_requests <= cabin_reg;

END ARCHITECTURE;