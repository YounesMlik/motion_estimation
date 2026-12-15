LIBRARY ieee;
USE ieee.std_logic_1164.ALL;
USE ieee.numeric_std.ALL;

USE work.math_pkg.ALL;

ENTITY frame_differencing_top IS
  GENERIC (
    G_PIXEL_WIDTH : POSITIVE := 8;
    G_LINE_WIDTH : POSITIVE := 5;
    G_NUM_ROW : POSITIVE := 5;
    G_THRESHOLD : NATURAL := 5
  );
  PORT (
    i_clk : IN STD_ULOGIC;
    i_aresetn : IN STD_ULOGIC;

    -- AXI4-Stream input
    s_axis_gray8_tvalid : IN STD_ULOGIC;
    s_axis_gray8_tready : OUT STD_ULOGIC;
    s_axis_gray8_tdata : IN STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
    s_axis_gray8_tuser : IN STD_ULOGIC; -- SOF
    s_axis_gray8_tlast : IN STD_ULOGIC; -- EOL

    -- AXI4-Stream output
    m_axis_gray8_tvalid : OUT STD_ULOGIC;
    m_axis_gray8_tready : IN STD_ULOGIC;
    m_axis_gray8_tdata : OUT STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);
    m_axis_gray8_tuser : OUT STD_ULOGIC; -- SOF
    m_axis_gray8_tlast : OUT STD_ULOGIC -- EOL
  );
END ENTITY;

ARCHITECTURE rtl OF frame_differencing_top IS

  CONSTANT C_FRAME_SIZE : POSITIVE := G_LINE_WIDTH * G_NUM_ROW;
  CONSTANT C_ADDR_WIDTH : POSITIVE := clog2(C_FRAME_SIZE);

  SIGNAL input_fire, output_ready : STD_ULOGIC;
  SIGNAL buffer_valid, buffer_ready : STD_ULOGIC;

  SIGNAL input_addr : unsigned(C_ADDR_WIDTH - 1 DOWNTO 0);

  SIGNAL old_pixel, new_pixel, difference :
  STD_ULOGIC_VECTOR(G_PIXEL_WIDTH - 1 DOWNTO 0);

  SIGNAL motion : STD_ULOGIC;

  SIGNAL response_user, response_last : STD_ULOGIC;
  SIGNAL response_has_previous, frame_initialized : STD_ULOGIC;

BEGIN

  -- Stream handshake
  s_axis_gray8_tready <= buffer_ready AND i_aresetn;
  input_fire <= s_axis_gray8_tvalid AND s_axis_gray8_tready;

  output_ready <= NOT m_axis_gray8_tvalid OR m_axis_gray8_tready;

  -- Raster addressing
  u_raster_position : ENTITY work.raster_position
    GENERIC MAP(
      G_LINE_WIDTH => G_LINE_WIDTH,
      G_NUM_ROW => G_NUM_ROW,
      G_ADDR_WIDTH => C_ADDR_WIDTH
    )
    PORT MAP(
      i_clk => i_clk,
      i_resetn => i_aresetn,
      i_valid => input_fire,
      i_sof => s_axis_gray8_tuser,
      o_addr => input_addr
    );

  -- Previous-frame storage
  u_frame_pixel_buffer : ENTITY work.frame_pixel_buffer
    GENERIC MAP(
      G_PIXEL_WIDTH => G_PIXEL_WIDTH,
      G_ADDR_WIDTH => C_ADDR_WIDTH,
      G_DEPTH => C_FRAME_SIZE
    )
    PORT MAP(
      i_clk => i_clk,
      i_resetn => i_aresetn,
      i_valid => input_fire,
      o_ready => buffer_ready,
      i_addr => input_addr,
      i_pixel => s_axis_gray8_tdata,
      o_valid => buffer_valid,
      i_ready => output_ready,
      o_old_pixel => old_pixel,
      o_new_pixel => new_pixel
    );

  -- Pixel difference
  u_frame_differencing : ENTITY work.frame_differencing
    GENERIC MAP(
      G_PIXEL_WIDTH => G_PIXEL_WIDTH
    )
    PORT MAP(
      i_valid => buffer_valid AND response_has_previous,
      i_old_pixel => old_pixel,
      i_new_pixel => new_pixel,
      o_difference => difference
    );

  -- Threshold
  u_threshold : ENTITY work.threshold
    GENERIC MAP(
      G_PIXEL_WIDTH => G_PIXEL_WIDTH,
      G_THRESHOLD => G_THRESHOLD
    )
    PORT MAP(
      i_valid => buffer_valid AND response_has_previous,
      i_difference => difference,
      o_motion => motion
    );

  -- Metadata, frame initialization and output register
  PROCESS (i_clk)
  BEGIN
    IF rising_edge(i_clk) THEN
      IF i_aresetn = '0' THEN
        response_user <= '0';
        response_last <= '0';
        response_has_previous <= '0';
        frame_initialized <= '0';

        m_axis_gray8_tvalid <= '0';
        m_axis_gray8_tdata <= (OTHERS => '0');
        m_axis_gray8_tuser <= '0';
        m_axis_gray8_tlast <= '0';

      ELSE
        IF input_fire = '1' THEN
          response_user <= s_axis_gray8_tuser;
          response_last <= s_axis_gray8_tlast;
          response_has_previous <= frame_initialized;

          IF input_addr = to_unsigned(C_FRAME_SIZE - 1, C_ADDR_WIDTH) THEN
            frame_initialized <= '1';
          END IF;
        END IF;

        IF output_ready = '1' THEN
          m_axis_gray8_tvalid <= buffer_valid;

          IF buffer_valid = '1' THEN
            m_axis_gray8_tdata <= (OTHERS => motion)
              WHEN response_has_previous = '1'
              ELSE
              (OTHERS => '0');

            m_axis_gray8_tuser <= response_user;
            m_axis_gray8_tlast <= response_last;
          END IF;
        END IF;
      END IF;
    END IF;
  END PROCESS;

END ARCHITECTURE;