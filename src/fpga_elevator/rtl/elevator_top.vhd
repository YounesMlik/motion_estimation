
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

USE work.elevator_pkg.ALL;

ENTITY elevator_top IS
    PORT (
        clk : IN STD_ULOGIC;
        rst : IN STD_ULOGIC;

        hall_up_raw : IN floor_requests_t;
        hall_down_raw : IN floor_requests_t;
        cabin_raw : IN floor_requests_t;

        hall_up_requests : OUT floor_requests_t;
        hall_down_requests : OUT floor_requests_t;
        cabin_requests : OUT floor_requests_t;

        current_floor : IN floor_index_t;
        target_floor : OUT floor_index_t;

        trip_direction : OUT direction_t;
        trip_distance : OUT floor_distance_t
    );
END ENTITY elevator_top;

ARCHITECTURE structural OF elevator_top IS

    SIGNAL hall_up_events : floor_requests_t;
    SIGNAL hall_down_events : floor_requests_t;
    SIGNAL cabin_events : floor_requests_t;

    SIGNAL hall_up_clear : floor_requests_t;
    SIGNAL hall_down_clear : floor_requests_t;
    SIGNAL cabin_clear : floor_requests_t;

BEGIN

    input_manager_inst : ENTITY work.input_manager
        PORT MAP(
            clk => clk,
            rst => rst,

            hall_up_raw => hall_up_raw,
            hall_down_raw => hall_down_raw,
            cabin_raw => cabin_raw,

            hall_up_events => hall_up_events,
            hall_down_events => hall_down_events,
            cabin_events => cabin_events
        );

    request_manager_inst : ENTITY work.request_manager
        PORT MAP(
            clk => clk,
            rst => rst,

            hall_up_events => hall_up_events,
            hall_down_events => hall_down_events,
            cabin_events => cabin_events,

            hall_up_requests => hall_up_requests,
            hall_down_requests => hall_down_requests,
            cabin_requests => cabin_requests,

            hall_up_clear => hall_up_clear,
            hall_down_clear => hall_down_clear,
            cabin_clear => cabin_clear
        );

    closest_scheduler_inst : ENTITY work.closest_scheduler
        PORT MAP(
            clk => clk,
            rst => rst,

            hall_up_requests => hall_up_requests,
            hall_down_requests => hall_down_requests,
            cabin_requests => cabin_requests,

            current_floor => current_floor,
            target_floor => target_floor
        );

    request_clear_generator_inst : ENTITY work.request_clear_generator
        PORT MAP(
            hall_up_clear => hall_up_clear,
            hall_down_clear => hall_down_clear,
            cabin_clear => cabin_clear,

            current_floor => current_floor,
            target_floor => target_floor
        );

    trip_planner : ENTITY work.trip_planner
        PORT MAP(
            current_floor => current_floor,
            target_floor => target_floor,
            
            direction => trip_direction,
            distance => trip_distance
        );

    
    -- drive_controller_inst : ENTITY work.drive_controller
    --     PORT MAP(
    --         trip_direction => trip_direction,
    --         trip_distance => trip_distance
    --     );

END ARCHITECTURE structural;