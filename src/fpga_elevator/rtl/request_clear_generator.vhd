LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

USE work.elevator_pkg.ALL;

ENTITY request_clear_generator IS
    PORT (
        current_floor : IN floor_index_t;
        target_floor : IN floor_index_t;

        hall_up_clear : OUT floor_requests_t;
        hall_down_clear : OUT floor_requests_t;
        cabin_clear : OUT floor_requests_t
    );
END ENTITY request_clear_generator;

ARCHITECTURE rtl OF request_clear_generator IS
BEGIN
    PROCESS (ALL)
    BEGIN
        hall_up_clear <= (OTHERS => '0');
        hall_down_clear <= (OTHERS => '0');
        cabin_clear <= (OTHERS => '0');

        IF current_floor = target_floor THEN
            hall_up_clear(current_floor) <= '1';
            hall_down_clear(current_floor) <= '1';
            cabin_clear(current_floor) <= '1';
        END IF;
    END PROCESS;
END ARCHITECTURE rtl;