
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;

ENTITY frame_serializer IS
    GENERIC (
        G_PIXEL_WIDTH : POSITIVE := 8;
        G_LINE_WIDTH : POSITIVE := 5;
        G_NUM_ROW : POSITIVE := 5
    );
    PORT (
        i_clk : IN STD_ULOGIC;
        i_aresetn : IN STD_ULOGIC;

        -- Parallel frame input
        s_axis_tvalid : IN STD_ULOGIC;
        s_axis_tready : OUT STD_ULOGIC;
        s_axis_tdata : IN STD_ULOGIC_VECTOR(
        G_LINE_WIDTH * G_NUM_ROW * G_PIXEL_WIDTH - 1 DOWNTO 0);

        -- Serial pixel output
        m_axis_tvalid : OUT STD_ULOGIC;
        m_axis_tready : IN STD_ULOGIC;
        m_axis_tdata : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
        m_axis_tuser : OUT STD_ULOGIC; -- SOF
        m_axis_tlast : OUT STD_ULOGIC -- EOL
    );
END ENTITY;

ARCHITECTURE rtl OF frame_serializer IS

    CONSTANT C_FRAME_SIZE : POSITIVE := G_LINE_WIDTH * G_NUM_ROW;

    SIGNAL frame_data : STD_ULOGIC_VECTOR(
    C_FRAME_SIZE * G_PIXEL_WIDTH - 1 DOWNTO 0);

    SIGNAL pixel_index : NATURAL RANGE 0 TO C_FRAME_SIZE - 1;

BEGIN

    s_axis_tready <= i_aresetn WHEN
        m_axis_tvalid = '0' OR
        (pixel_index = C_FRAME_SIZE - 1 AND m_axis_tready = '1')
        ELSE
        '0';

    m_axis_tdata <= frame_data(
        (pixel_index + 1) * G_PIXEL_WIDTH - 1
        DOWNTO pixel_index * G_PIXEL_WIDTH);

    m_axis_tuser <= '1' WHEN pixel_index = 0 ELSE
        '0';

    m_axis_tlast <= '1'
        WHEN pixel_index MOD G_LINE_WIDTH = G_LINE_WIDTH - 1
        ELSE
        '0';

    PROCESS (i_clk)
    BEGIN
        IF rising_edge(i_clk) THEN
            IF i_aresetn = '0' THEN
                pixel_index <= 0;
                m_axis_tvalid <= '0';

            ELSIF s_axis_tvalid = '1' AND s_axis_tready = '1' THEN
                frame_data <= s_axis_tdata;
                pixel_index <= 0;
                m_axis_tvalid <= '1';

            ELSIF m_axis_tvalid = '1' AND m_axis_tready = '1' THEN
                IF pixel_index = C_FRAME_SIZE - 1 THEN
                    pixel_index <= 0;
                    m_axis_tvalid <= '0';
                ELSE
                    pixel_index <= pixel_index + 1;
                END IF;
            END IF;
        END IF;
    END PROCESS;

END ARCHITECTURE;