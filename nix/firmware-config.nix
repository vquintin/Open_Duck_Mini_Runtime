# Extra config.txt lines for one duck's firmware, e.g. a second I2C bus for
# its OLED eyes:
#
#     duck.firmwareConfig = [ "dtparam=i2c_vc=on" ];
#
# nix/rpi-image.nix appends them to the image's config.txt and, on a flashed
# duck, the activation script adds whichever is missing; like the IMU's
# i2c-gpio line they take effect at the next reboot. Only dtparam lines and
# overlays the firmware already ships (or that rpi-image.nix copies) belong
# here. Lines dropped from the list are not removed from a flashed duck.
{ lib, ... }:
{
  options.duck.firmwareConfig = lib.mkOption {
    type = lib.types.listOf lib.types.str;
    default = [ ];
    example = [ "dtparam=i2c_vc=on" "dtparam=i2c_vc_baudrate=400000" ];
    description = ''
      Lines appended to the firmware's config.txt ([all] section), after the
      IMU's i2c-gpio overlay. Applied at the next reboot.
    '';
  };
}
