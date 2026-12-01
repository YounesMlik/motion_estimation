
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
        cabin_requests : OUT floor_requests_t
    );
END ENTITY elevator_top;

ARCHITECTURE structural OF elevator_top IS

    SIGNAL hall_up_events : floor_requests_t;
    SIGNAL hall_down_events : floor_requests_t;
    SIGNAL cabin_events : floor_requests_t;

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

            hall_up_clear => "0000",
            hall_down_clear => "0000",
            cabin_clear => "0000"
        );

END ARCHITECTURE structural;