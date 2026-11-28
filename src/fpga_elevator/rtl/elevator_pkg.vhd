
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

PACKAGE elevator_pkg IS

    CONSTANT FLOORS : POSITIVE := 4;

    CONSTANT CLOCK_FREQUENCY_HZ : POSITIVE := 50_000_000;
    CONSTANT DEBOUNCE_TIME_MS : POSITIVE := 10;
    CONSTANT DEBOUNCE_CYCLES : POSITIVE :=
    CLOCK_FREQUENCY_HZ / 1_000 * DEBOUNCE_TIME_MS;

    SUBTYPE floor_t IS NATURAL RANGE 1 TO FLOORS;
    SUBTYPE floor_index_t IS NATURAL RANGE 0 TO FLOORS - 1;
    SUBTYPE floor_distance_t IS NATURAL RANGE 0 TO FLOORS - 1;
    SUBTYPE scheduler_distance_t IS NATURAL RANGE 0 TO FLOORS;

    TYPE floor_requests_t IS ARRAY (floor_index_t) OF STD_ULOGIC;

    TYPE direction_t IS (
        DIR_IDLE,
        DIR_UP,
        DIR_DOWN
    );

    TYPE door_state_t IS (
        DOOR_CLOSED,
        DOOR_OPENING,
        DOOR_OPEN,
        DOOR_CLOSING
    );

END PACKAGE elevator_pkg;