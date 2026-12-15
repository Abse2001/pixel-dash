#!/usr/bin/env python3
"""Create hardware-matched ADV isolation VGA DTS variant; do not select it for the MS board."""
import pathlib
p=pathlib.Path(__file__).resolve().parent;root=p.parents[2];s=(root/'software/am3354-cm4/board/dts/ti/omap/am3354-cm4.dts').read_text();start=s.index(' hdmi_tx_in: panel-hdmi-tx {');i=s.index('{',start);depth=1;j=i+1
while depth:
 if s[j]=='{':depth+=1
 if s[j]=='}':depth-=1
 j+=1
assert s[j]==';';s=s[:start]+''' adv1v8: regulator-adv1v8 {
  compatible = "regulator-fixed"; regulator-name = "adv1v8-independent";
  regulator-min-microvolt = <1800000>; regulator-max-microvolt = <1800000>;
  regulator-always-on;
 };
 adv3v3: regulator-adv3v3 {
  compatible = "regulator-fixed"; regulator-name = "adv3v3";
  regulator-min-microvolt = <3300000>; regulator-max-microvolt = <3300000>;
  regulator-always-on;
 };
 hdmi_connector: connector { compatible = "hdmi-connector"; type = "a";
  port { hdmi_conn_in: endpoint { remote-endpoint = <&adv7513_out>; }; };
 };
'''+s[j+1:];s=s.replace('remote-endpoint = <&hdmi_tx_ep>','remote-endpoint = <&adv7513_in>').replace('max-pixelclock = <74250>','max-pixelclock = <25175>').replace('/* kHz; 720p cap, OPP100 required */','/* kHz; isolated VGA candidate, OPP50 bounds used */')
s+='''
/* ADV7513 + isolated 20-wire RGB565/sync/clock candidate ONLY. Old MS init must be absent. */
&hdmi_i2c {
 adv7513: hdmi-transmitter@39 {
  compatible = "adi,adv7513"; reg = <0x39>;
  avdd-supply = <&adv1v8>; dvdd-supply = <&adv1v8>; pvdd-supply = <&adv1v8>;
  bgvdd-supply = <&adv1v8>; dvdd-3v-supply = <&adv3v3>;
  adi,input-depth = <8>; adi,input-colorspace = "rgb"; adi,input-clock = "1x";
  adi,clock-delay = <0>;
  ports { #address-cells = <1>; #size-cells = <0>;
   port@0 { reg = <0>; adv7513_in: endpoint { remote-endpoint = <&lcdc_ep>; }; };
   port@1 { reg = <1>; adv7513_out: endpoint { remote-endpoint = <&hdmi_conn_in>; }; };
  };
 };
};
/* OE defaults HIGH via pullup in hardware. Enable only after supply bringup and ADV identity check.
 * Reuse GPIO1_27 control with an open-drain low; old reset pulldown must be removed.
 * No early GPIO hog, because that would defeat deliberate startup isolation.
 */
'''
import re
s=re.sub(r'/\* MS7210 HDMI transmitter.*?\*/', '/* ADV7513 isolated VGA candidate; OE starts as input with pull-up. */',s,flags=re.S)
s=re.sub(r'/\* HDMI_RST_N \(ball.*?\*/','/* GPIO1_27 is active-low video OE; default input pull-up keeps isolation disabled. */',s,flags=re.S)
s=s.replace('AM335X_PIN_GPMC_A11, PIN_OUTPUT_PULLDOWN, MUX_MODE7','AM335X_PIN_GPMC_A11, PIN_INPUT_PULLUP, MUX_MODE7')
s=s.replace('HDMI_RST_N','ADV_VIDEO_OE_N')
(p/'am3354-cm4-adv7513-isolated-vga.dts').write_text(s)
(p/'linux-adv7513.fragment').write_text('CONFIG_DRM_I2C_ADV7511=y\nCONFIG_DRM_I2C_ADV7511_CEC=n\n')
print('Created separate VGA DTS/DRM fragment; full image integration and OE startup service pending')
