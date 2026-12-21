LIBRARY ieee;
USE ieee.std_logic_1164.ALL;
USE ieee.numeric_std.ALL;

USE work.math_pkg.ALL;

ENTITY sequential_background_buffer IS
    GENERIC (
        G_PIXEL_WIDTH : POSITIVE := 8;
        G_LINE_WIDTH : POSITIVE := 640;
        G_NUM_ROW : POSITIVE := 480;
        G_SUBSAMPLING_FACTOR : POSITIVE := 16
    );
    PORT (
        i_clk : IN STD_ULOGIC;
        i_resetn : IN STD_ULOGIC;

        -- Request interface
        i_valid : IN STD_ULOGIC;
        o_ready : OUT STD_ULOGIC;
        i_sof : IN STD_ULOGIC;
        i_pixel : IN STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

        -- Response interface
        o_valid : OUT STD_ULOGIC;
        i_ready : IN STD_ULOGIC;
        o_old_pixel : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
        o_new_pixel : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
        o_has_previous : OUT STD_ULOGIC;

        -- Classification feedback
        i_motion : IN STD_ULOGIC
    );
END ENTITY;

ARCHITECTURE rtl OF sequential_background_buffer IS

    CONSTANT C_FRAME_SIZE : POSITIVE :=
    G_LINE_WIDTH * G_NUM_ROW;

    CONSTANT C_ADDR_WIDTH : POSITIVE :=
    clog2(C_FRAME_SIZE);

    CONSTANT C_UPDATE_DELAY : POSITIVE :=
    G_LINE_WIDTH + 1;

    SUBTYPE pixel_t IS
    STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

    TYPE memory_t IS ARRAY (0 TO C_FRAME_SIZE - 1)
    OF pixel_t;

    TYPE delay_t IS ARRAY (0 TO C_UPDATE_DELAY - 1)
    OF pixel_t;

    TYPE offset_t IS ARRAY (0 TO 8)
    OF INTEGER RANGE -1 TO 1;

    CONSTANT C_DY : offset_t :=
    (-1, -1, -1, 0, 0, 0, 1, 1, 1);

    CONSTANT C_DX : offset_t :=
    (-1, 0, 1, -1, 0, 1, -1, 0, 1);

    SIGNAL memory : memory_t;

    SIGNAL delayed_pixels : delay_t;

    SIGNAL delayed_valid :
    STD_ULOGIC_VECTOR(0 TO C_UPDATE_DELAY - 1);

    SIGNAL input_addr : UNSIGNED(C_ADDR_WIDTH - 1 DOWNTO 0);

    SIGNAL input_fire, response_fire : STD_ULOGIC;

    SIGNAL response_position :
    NATURAL RANGE 0 TO C_FRAME_SIZE - 1;

    SIGNAL frame_initialized : STD_ULOGIC;
    SIGNAL frame_pending : STD_ULOGIC;

    SIGNAL phase :
    NATURAL RANGE 0 TO G_SUBSAMPLING_FACTOR - 1;

    SIGNAL neighbor :
    NATURAL RANGE 0 TO 8;

    SIGNAL draining : STD_ULOGIC;

    SIGNAL drain_count :
    NATURAL RANGE 0 TO C_UPDATE_DELAY - 1;

    SIGNAL update_position :
    NATURAL RANGE 0 TO C_FRAME_SIZE + C_UPDATE_DELAY - 1;

    FUNCTION grid_index(
        y : NATURAL;
        x : NATURAL
    ) RETURN NATURAL IS
        VARIABLE result : NATURAL := 0;
        VARIABLE row_bits : NATURAL := y;
        VARIABLE col_bits : NATURAL := x;
        VARIABLE weight : NATURAL := 1;
    BEGIN
        WHILE weight < G_SUBSAMPLING_FACTOR LOOP

            result := result + (col_bits MOD 2) * weight;

            col_bits := col_bits / 2;
            weight := weight * 2;

            IF weight < G_SUBSAMPLING_FACTOR THEN
                result := result + (row_bits MOD 2) * weight;

                row_bits := row_bits / 2;
                weight := weight * 2;
            END IF;

        END LOOP;

        RETURN result;
    END FUNCTION;

BEGIN

    ASSERT G_SUBSAMPLING_FACTOR =
    2 ** clog2(G_SUBSAMPLING_FACTOR)
    OR G_SUBSAMPLING_FACTOR = 1
    REPORT "G_SUBSAMPLING_FACTOR must be a power of two"
        SEVERITY failure;

    -- Stream handshake
    o_ready <= (NOT o_valid OR i_ready)
        AND NOT frame_pending
        AND NOT draining
        AND i_resetn;

    input_fire <= i_valid AND o_ready;
    response_fire <= o_valid AND i_ready AND i_resetn;

    -- Sequential read addressing
    u_raster_position : ENTITY work.raster_position
        GENERIC MAP(
            G_LINE_WIDTH => G_LINE_WIDTH,
            G_NUM_ROW => G_NUM_ROW,
            G_ADDR_WIDTH => C_ADDR_WIDTH
        )
        PORT MAP(
            i_clk => i_clk,
            i_resetn => i_resetn,
            i_valid => input_fire,
            i_sof => i_sof,
            o_addr => input_addr
        );

    PROCESS (i_clk)
        VARIABLE position : NATURAL;

        VARIABLE y, x : INTEGER;
        VARIABLE ny, nx : INTEGER;

        VARIABLE source_position : NATURAL;
        VARIABLE destination_position : NATURAL;

        VARIABLE update_valid : STD_ULOGIC;
    BEGIN
        IF rising_edge(i_clk) THEN

            IF i_resetn = '0' THEN

                o_valid <= '0';
                o_has_previous <= '0';

                frame_initialized <= '0';
                frame_pending <= '0';

                phase <= 0;
                neighbor <= 0;

                draining <= '0';
                drain_count <= 0;
                update_position <= 0;

                delayed_valid <= (OTHERS => '0');

            ELSE

                -- Background read
                IF input_fire = '1' THEN

                    position := to_integer(input_addr);

                    o_old_pixel <= memory(position);
                    o_new_pixel <= i_pixel;
                    o_has_previous <= frame_initialized;

                    response_position <= position;
                    o_valid <= '1';

                    -- Prevent the next frame from entering
                    -- until all current updates are committed.
                    IF position = C_FRAME_SIZE - 1 THEN
                        frame_pending <= '1';
                    END IF;

                ELSIF response_fire = '1' THEN

                    o_valid <= '0';

                END IF;

                -- Initialize background from the first frame.
                IF response_fire = '1'
                    AND frame_initialized = '0' THEN

                    memory(response_position) <= o_new_pixel;

                    IF response_position = C_FRAME_SIZE - 1 THEN
                        frame_initialized <= '1';
                        frame_pending <= '0';
                    END IF;

                    -- Normal update or end-of-frame drain
                ELSIF response_fire = '1' OR draining = '1' THEN

                    -- Commit the oldest delayed update.
                    IF delayed_valid(C_UPDATE_DELAY - 1) = '1'
                        AND update_position >= C_UPDATE_DELAY THEN

                        source_position :=
                            update_position - C_UPDATE_DELAY;

                        y := source_position / G_LINE_WIDTH;
                        x := source_position MOD G_LINE_WIDTH;

                        ny := y + C_DY(neighbor);
                        nx := x + C_DX(neighbor);

                        IF ny >= 0 AND ny < G_NUM_ROW
                            AND nx >= 0 AND nx < G_LINE_WIDTH THEN

                            destination_position :=
                                ny * G_LINE_WIDTH + nx;

                            memory(destination_position) <=
                            delayed_pixels(C_UPDATE_DELAY - 1);

                        END IF;

                    END IF;

                    -- Advance delayed-update pipeline.
                    FOR i IN C_UPDATE_DELAY - 1 DOWNTO 1 LOOP
                        delayed_pixels(i) <= delayed_pixels(i - 1);
                        delayed_valid(i) <= delayed_valid(i - 1);
                    END LOOP;

                    update_valid := '0';

                    IF response_fire = '1' THEN

                        y := response_position / G_LINE_WIDTH;
                        x := response_position MOD G_LINE_WIDTH;

                        IF i_motion = '0'
                            AND grid_index(y, x) = phase THEN

                            update_valid := '1';

                        END IF;

                        delayed_pixels(0) <= o_new_pixel;

                    END IF;

                    delayed_valid(0) <= update_valid;

                    -- End-of-frame handling
                    IF draining = '1' THEN

                        IF drain_count = C_UPDATE_DELAY - 1 THEN

                            draining <= '0';
                            drain_count <= 0;
                            frame_pending <= '0';
                            update_position <= 0;

                            -- Advance deterministic schedule.
                            IF phase = G_SUBSAMPLING_FACTOR - 1 THEN

                                phase <= 0;

                                IF neighbor = 8 THEN
                                    neighbor <= 0;
                                ELSE
                                    neighbor <= neighbor + 1;
                                END IF;

                            ELSE
                                phase <= phase + 1;
                            END IF;

                        ELSE

                            drain_count <= drain_count + 1;
                            update_position <= update_position + 1;

                        END IF;

                    ELSE

                        update_position <= update_position + 1;

                        IF response_position = C_FRAME_SIZE - 1 THEN
                            draining <= '1';
                            drain_count <= 0;
                        END IF;

                    END IF;

                END IF;

            END IF;

        END IF;
    END PROCESS;

END ARCHITECTURE;