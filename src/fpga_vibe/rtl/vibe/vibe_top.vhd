library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use work.math_pkg.all;

entity vibe_top is
    generic (
        G_PIXEL_WIDTH : positive := 8;
        G_LINE_WIDTH : positive := 640;
        G_NUM_ROW : positive := 480;
        G_RADIUS : positive := 20;
        G_SUBSAMPLING_FACTOR : positive := 16;
        G_MEDIAN_FILTER : boolean := true
    );
    port (
        i_clk, i_aresetn : in std_ulogic;
        s_axis_gray8_tvalid : in std_ulogic;
        s_axis_gray8_tready : out std_ulogic;
        s_axis_gray8_tdata : in std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
        s_axis_gray8_tuser, s_axis_gray8_tlast : in std_ulogic;
        m_axis_gray8_tvalid : out std_ulogic;
        m_axis_gray8_tready : in std_ulogic;
        m_axis_gray8_tdata : out std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
        m_axis_gray8_tuser, m_axis_gray8_tlast : out std_ulogic
    );
end entity;

architecture rtl of vibe_top is
    signal raw_valid, raw_ready, raw_user, raw_last : std_ulogic;
    signal raw_data : std_ulogic_vector(G_PIXEL_WIDTH-1 downto 0);
begin
    u_core : entity work.vibe_core
        generic map(G_PIXEL_WIDTH, G_LINE_WIDTH, G_NUM_ROW, G_RADIUS, G_SUBSAMPLING_FACTOR)
        port map(i_clk, i_aresetn, s_axis_gray8_tvalid, s_axis_gray8_tready,
                 s_axis_gray8_tdata, s_axis_gray8_tuser, s_axis_gray8_tlast,
                 raw_valid, raw_ready, raw_data, raw_user, raw_last);
    g_median : if G_MEDIAN_FILTER generate
        u_median : entity work.binary_median_filter
            generic map(G_PIXEL_WIDTH, G_LINE_WIDTH, G_NUM_ROW)
            port map(i_clk, i_aresetn, raw_valid, raw_ready, raw_data, raw_user, raw_last,
                     m_axis_gray8_tvalid, m_axis_gray8_tready, m_axis_gray8_tdata,
                     m_axis_gray8_tuser, m_axis_gray8_tlast);
    end generate;
    g_bypass : if not G_MEDIAN_FILTER generate
        raw_ready <= m_axis_gray8_tready;
        m_axis_gray8_tvalid <= raw_valid;
        m_axis_gray8_tdata <= raw_data;
        m_axis_gray8_tuser <= raw_user;
        m_axis_gray8_tlast <= raw_last;
    end generate;
end architecture;
