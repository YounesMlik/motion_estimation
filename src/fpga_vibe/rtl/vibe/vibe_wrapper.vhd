
LIBRARY ieee;
USE ieee.std_logic_1164.ALL;
USE ieee.numeric_std.ALL;

ENTITY frame_differencing_wrapper IS
  GENERIC (
    G_PIXEL_WIDTH : POSITIVE := 8;
    G_LINE_WIDTH : POSITIVE := 100;
    G_NUM_ROW : POSITIVE := 100;
    G_RADIUS : POSITIVE := 50;
    G_SUBSAMPLING_FACTOR : POSITIVE := 32
  );
  PORT (
    i_clk : IN STD_ULOGIC;
    i_aresetn : IN STD_ULOGIC;

    -- AXI4-Stream input
    s_axis_gray8_tvalid : IN STD_ULOGIC;
    s_axis_gray8_tready : OUT STD_ULOGIC;
    s_axis_gray8_tdata : IN STD_ULOGIC_VECTOR((G_LINE_WIDTH * G_NUM_ROW * G_PIXEL_WIDTH) - 1 DOWNTO 0);

    -- AXI4-Stream output
    m_axis_gray8_tvalid : OUT STD_ULOGIC;
    m_axis_gray8_tready : IN STD_ULOGIC;
    m_axis_gray8_tdata : OUT STD_ULOGIC_VECTOR((G_LINE_WIDTH * G_NUM_ROW * G_PIXEL_WIDTH) - 1 DOWNTO 0)
  );
END ENTITY;

ARCHITECTURE rtl OF frame_differencing_wrapper IS

  SIGNAL tx_valid, tx_ready, tx_user, tx_last : STD_ULOGIC;
  SIGNAL rx_valid, rx_ready : STD_ULOGIC;

  SIGNAL tx_data, rx_data :
  STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

BEGIN

  u_serializer : ENTITY work.frame_serializer
    GENERIC MAP(
      G_PIXEL_WIDTH => G_PIXEL_WIDTH,
      G_LINE_WIDTH => G_LINE_WIDTH,
      G_NUM_ROW => G_NUM_ROW
    )
    PORT MAP(
      i_clk => i_clk,
      i_aresetn => i_aresetn,

      s_axis_tvalid => s_axis_gray8_tvalid,
      s_axis_tready => s_axis_gray8_tready,
      s_axis_tdata => s_axis_gray8_tdata,

      m_axis_tvalid => tx_valid,
      m_axis_tready => tx_ready,
      m_axis_tdata => tx_data,
      m_axis_tuser => tx_user,
      m_axis_tlast => tx_last
    );

  u_algorithm : ENTITY work.vibe_top
    GENERIC MAP(
      G_PIXEL_WIDTH => G_PIXEL_WIDTH,
      G_LINE_WIDTH => G_LINE_WIDTH,
      G_NUM_ROW => G_NUM_ROW,
      G_RADIUS => G_RADIUS,
      G_SUBSAMPLING_FACTOR => G_SUBSAMPLING_FACTOR
    )
    PORT MAP(
      i_clk => i_clk,
      i_aresetn => i_aresetn,

      s_axis_gray8_tvalid => tx_valid,
      s_axis_gray8_tready => tx_ready,
      s_axis_gray8_tdata => tx_data,
      s_axis_gray8_tuser => tx_user,
      s_axis_gray8_tlast => tx_last,

      m_axis_gray8_tvalid => rx_valid,
      m_axis_gray8_tready => rx_ready,
      m_axis_gray8_tdata => rx_data,
      m_axis_gray8_tuser => OPEN,
      m_axis_gray8_tlast => OPEN
    );

  u_deserializer : ENTITY work.frame_deserializer
    GENERIC MAP(
      G_PIXEL_WIDTH => G_PIXEL_WIDTH,
      G_LINE_WIDTH => G_LINE_WIDTH,
      G_NUM_ROW => G_NUM_ROW
    )
    PORT MAP(
      i_clk => i_clk,
      i_aresetn => i_aresetn,

      s_axis_tvalid => rx_valid,
      s_axis_tready => rx_ready,
      s_axis_tdata => rx_data,

      m_axis_tvalid => m_axis_gray8_tvalid,
      m_axis_tready => m_axis_gray8_tready,
      m_axis_tdata => m_axis_gray8_tdata
    );

END ARCHITECTURE;