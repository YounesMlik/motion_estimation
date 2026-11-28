USE work.elevator_pkg.ALL;

ARCHITECTURE structural OF elevator_top IS

    SIGNAL hall_up_events : STD_LOGIC_VECTOR(FLOORS - 1 DOWNTO 0);
    SIGNAL hall_up_requests : STD_LOGIC_VECTOR(FLOORS - 1 DOWNTO 0);

BEGIN

    button_conditioner_inst : ENTITY work.button_conditioner
        GENERIC MAP(
            BUTTONS => FLOORS
        )
        PORT MAP(
            clk => clk,
            rst => rst,
            button_raw => hall_up_raw,
            button_events => hall_up_events
        );

    request_manager_inst : ENTITY work.request_manager
        GENERIC MAP(
            FLOORS => FLOORS
        )
        PORT MAP(
            clk => clk,
            rst => rst,

            hall_up_events => hall_up_events,

            -- Connect remaining ports here.
            hall_up_requests => hall_up_requests

            -- Other connections omitted.
        );

END ARCHITECTURE;