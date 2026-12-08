
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

USE work.elevator_pkg.ALL;

ENTITY closest_scheduler IS
    PORT (
        clk : IN STD_ULOGIC;
        rst : IN STD_ULOGIC;

        hall_up_requests : IN floor_requests_t;
        hall_down_requests : IN floor_requests_t;
        cabin_requests : IN floor_requests_t;

        current_floor : IN floor_index_t;
        target_floor : OUT floor_index_t
    );
END ENTITY;

ARCHITECTURE rtl OF closest_scheduler IS

BEGIN

    PROCESS (ALL)
        VARIABLE closest_floor : floor_index_t;
        VARIABLE closest_distance : scheduler_distance_t;
        VARIABLE distance : floor_distance_t;
        VARIABLE requested : BOOLEAN;
    BEGIN
        closest_floor := current_floor;
        closest_distance := FLOORS;

        FOR i IN floor_index_t LOOP
            requested :=
                hall_up_requests(i) = '1' OR
                hall_down_requests(i) = '1' OR
                cabin_requests(i) = '1';

            IF requested THEN
                IF i >= current_floor THEN
                    distance := i - current_floor;
                ELSE
                    distance := current_floor - (i);
                END IF;

                IF distance < closest_distance THEN
                    closest_distance := distance;
                    closest_floor := i;
                END IF;
            END IF;
        END LOOP;

        target_floor <= closest_floor;
    END PROCESS;

END ARCHITECTURE;