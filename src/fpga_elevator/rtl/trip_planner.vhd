
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

USE work.elevator_pkg.ALL;

ENTITY trip_planner IS
    PORT (
        current_floor : IN floor_index_t;
        target_floor : IN floor_index_t;

        direction : OUT direction_t;
        distance : OUT floor_distance_t
    );
END ENTITY trip_planner;

ARCHITECTURE combinational OF trip_planner IS
BEGIN

    PROCESS (ALL)
    BEGIN

        IF target_floor > current_floor THEN
            direction <= DIR_UP;
            distance <= target_floor - current_floor;

        ELSIF target_floor < current_floor THEN
            direction <= DIR_DOWN;
            distance <= current_floor - target_floor;

        ELSE
            direction <= DIR_IDLE;
            distance <= 0;
        END IF;

    END PROCESS;

END ARCHITECTURE combinational;