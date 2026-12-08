
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

USE work.elevator_pkg.ALL;

ENTITY collective_scheduler IS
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

ARCHITECTURE rtl OF collective_scheduler IS

    SIGNAL direction : direction_t := DIR_IDLE;
    SIGNAL next_direction : direction_t;

    FUNCTION has_request (
        floor : floor_index_t;
        hall_up : floor_requests_t;
        hall_down : floor_requests_t;
        cabin : floor_requests_t
    ) RETURN BOOLEAN IS
    BEGIN
        RETURN hall_up(floor) = '1'
        OR hall_down(floor) = '1'
        OR cabin(floor) = '1';
    END FUNCTION;
    FUNCTION has_eligible_request (
        floor : floor_index_t;
        direction : direction_t;
        hall_up : floor_requests_t;
        hall_down : floor_requests_t;
        cabin : floor_requests_t
    ) RETURN BOOLEAN IS
    BEGIN
        CASE direction IS
            WHEN DIR_UP =>
                RETURN hall_up(floor) = '1'
                OR cabin(floor) = '1';

            WHEN DIR_DOWN =>
                RETURN hall_down(floor) = '1'
                OR cabin(floor) = '1';

            WHEN DIR_IDLE =>
                RETURN has_request(floor, hall_up, hall_down, cabin);
        END CASE;
    END FUNCTION;
    FUNCTION find_nearest_request (
        current_floor : floor_index_t;
        direction : direction_t;
        hall_up : floor_requests_t;
        hall_down : floor_requests_t;
        cabin : floor_requests_t
    ) RETURN floor_index_t IS

        VARIABLE nearest_floor : floor_index_t := current_floor;
        VARIABLE nearest_eligible : floor_index_t := current_floor;

        VARIABLE nearest_distance : scheduler_distance_t := FLOORS;
        VARIABLE eligible_distance : scheduler_distance_t := FLOORS;

        VARIABLE distance : scheduler_distance_t;

    BEGIN
        FOR i IN floor_index_t LOOP

            IF i /= current_floor AND
                has_request(i, hall_up, hall_down, cabin)
                THEN

                IF direction = DIR_IDLE
                    OR (direction = DIR_UP AND i > current_floor)
                    OR (direction = DIR_DOWN AND i < current_floor)
                    THEN

                    IF i > current_floor THEN
                        distance := i - current_floor;
                    ELSE
                        distance := current_floor - i;
                    END IF;

                    IF distance < nearest_distance THEN
                        nearest_distance := distance;
                        nearest_floor := i;
                    END IF;

                    IF has_eligible_request(
                        i, direction, hall_up, hall_down, cabin
                        ) AND distance < eligible_distance THEN
                        eligible_distance := distance;
                        nearest_eligible := i;
                    END IF;

                END IF;

            END IF;

        END LOOP;

        IF eligible_distance < FLOORS THEN
            RETURN nearest_eligible;
        END IF;

        RETURN nearest_floor;

    END FUNCTION;
    FUNCTION select_direction(
        current_floor : floor_index_t;
        direction : direction_t;
        hall_up : floor_requests_t;
        hall_down : floor_requests_t;
        cabin : floor_requests_t
    ) RETURN direction_t IS
        VARIABLE nearest_floor : floor_index_t;
        VARIABLE requests_ahead : BOOLEAN := FALSE;
        VARIABLE requests_behind : BOOLEAN := FALSE;
        VARIABLE eligible_ahead : BOOLEAN := FALSE;
        VARIABLE opposite_direction : direction_t;
    BEGIN
        IF direction = DIR_IDLE THEN
            nearest_floor := find_nearest_request(
                current_floor, DIR_IDLE, hall_up, hall_down, cabin
                );

            IF nearest_floor > current_floor THEN
                RETURN DIR_UP;
            ELSIF nearest_floor < current_floor THEN
                RETURN DIR_DOWN;
            ELSE
                RETURN DIR_IDLE;
            END IF;
        END IF;

        IF direction = DIR_UP THEN
            opposite_direction := DIR_DOWN;
        ELSE
            opposite_direction := DIR_UP;
        END IF;

        -- An opposite-direction hall call at the current floor
        -- takes precedence over continuing the current sweep.
        IF has_eligible_request(
            current_floor, opposite_direction,
            hall_up, hall_down, cabin
            ) AND NOT has_eligible_request(
            current_floor, direction,
            hall_up, hall_down, cabin
            ) THEN
            RETURN opposite_direction;
        END IF;

        -- Classify pending requests.
        FOR i IN floor_index_t LOOP

            IF i /= current_floor AND
                has_request(i, hall_up, hall_down, cabin)
                THEN

                IF (direction = DIR_UP AND i > current_floor)
                    OR (direction = DIR_DOWN AND i < current_floor)
                    THEN
                    requests_ahead := TRUE;

                    IF has_eligible_request(
                        i, direction, hall_up, hall_down, cabin
                        ) THEN
                        eligible_ahead := TRUE;
                    END IF;

                ELSE
                    requests_behind := TRUE;
                END IF;

            END IF;

        END LOOP;

        -- Continue, reverse, or become idle.
        IF eligible_ahead THEN
            RETURN direction;

        ELSIF requests_behind THEN
            RETURN opposite_direction;

        ELSIF requests_ahead THEN
            -- Approach deferred calls when there is nowhere else to go.
            RETURN direction;

        ELSE
            RETURN DIR_IDLE;
        END IF;

    END FUNCTION;

BEGIN

    PROCESS (clk)
    BEGIN
        IF rising_edge(clk) THEN
            IF rst = '1' THEN
                direction <= DIR_IDLE;
            ELSE
                direction <= next_direction;
            END IF;
        END IF;
    END PROCESS;

    PROCESS (ALL)
        VARIABLE selected_direction : direction_t;
    BEGIN
        selected_direction := select_direction(
            current_floor,
            direction,
            hall_up_requests,
            hall_down_requests,
            cabin_requests
            );

        next_direction <= selected_direction;

        target_floor <= find_nearest_request(
            current_floor,
            selected_direction,
            hall_up_requests,
            hall_down_requests,
            cabin_requests
            );
    END PROCESS;

END ARCHITECTURE;