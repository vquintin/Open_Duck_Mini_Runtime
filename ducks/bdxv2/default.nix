# bdxv2: a second Open Duck Mini, a Raspberry Pi Zero 2 W, with its IMU mounted
# upside down. Everything specific to this robot goes here; the shared Pi image
# is in nix/rpi-image.nix.
{ lib, ... }:
{
  networking.hostName = "bdxv2";
  duck.user = "bdxv2";

  # Wi-Fi networks, most preferred first; each one's passphrase goes in
  # wireless.env on the firmware partition, as psk_<ssid> (see nix/wifi.nix).
  duck.wifiNetworks = [ "Okartie" "kazoboner" "O-P1-K-nooby" ];
  # Pinned so that /etc being an overlay doesn't hand the duck a new one (and
  # its journal a new directory) on every boot.
  environment.etc.machine-id.text = "1798b7897f922e6449fc281238e977e0\n";

  # Two SSD1306 OLEDs as eyes (mini_bdx_runtime/oled_eyes.py, which has the
  # module reference, the wiring and the address change): 0.96" 128x64 I2C
  # modules (JMD0.96D-1), VCC on 3.3 V (pin 1), GND, SDA on pin 27, SCL on
  # pin 28, both in parallel; the right eye moved to 0x3D (its 0x78/0x7A
  # resistor on 0x7A). On BSC0, GPIO 0/1, away from the IMU's bit-banged
  # bus on 2/3. On a
  # Pi that isn't a Compute Module, i2c_vc is how BSC0 reaches those pins
  # (the i2c0 overlay's README): it shows up as /dev/i2c-0. 400 kHz: a frame
  # is ~1 KB per screen.
  duck.firmwareConfig = [ "dtparam=i2c_vc=on" "dtparam=i2c_vc_baudrate=400000" ];

  # The PS5 DualSense; bonded on first boot (hold Create + PS), then reconnects
  # on its own.
  services.open-duck.controller.address = "AC:36:1B:87:2A:2D";

  # Password logins over SSH, as well as the keys (which colmena deploys with).
  users.users.bdxv2.initialPassword = "bdx";
  services.openssh.settings.PasswordAuthentication = true;
  users.users.bdxv2.openssh.authorizedKeys.keys = [
    # From nixos-config (modules/meta/keys.nix, my.sshKeys).
    "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQC1pc8NFhXyHkzqasmVCpReT0ctaGB7oIyY2WGMDjtqsyc8KaOglPKGX8ibyx6hITB4/81qKffeJ8uNdNW549wlOTvOMnBptDXBrOC+JtNWfz94jwWipWT3AEaeLKsMuNJKxPm+VN0wyg8Mv6J4stWcrPTVAyv8FrM4siV3yyVF6i1PsANhnSa/z++uZNieDCoGl/Nit5m8JI45vaQ/ZHNZ8Hr88Sl5C/RMdp545bTedunlAnCDcMivrjfz9flwQ1OU57fI5n0hq6y+zcUHCbYsU+9/ZXIZon6dgM5b9nUX6kxQwse0ZJv1IvxGae/8zFxOhKVUfUyZtSZ7WNDXrjIEvF9HehYuu+wQ9E7EdFN6BPewUsWLHzp0f6FWuLERq3S28B0hkyFGSu8tdjHH0dZH8pluzfepZbSl5L4FKQCV9VEnViLEKSd+mKuvAbBuoyoJPL3GZ0CFTOVpp3yS1/p7+Qe2H8wtJv3zCghpC1pddG+LJfnujltNczJmk5lIrfk= virgile@laptop-vquintin"
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDGgsoGWvO4ZtWyjJMpJ+beie8/+JTFFWDAQyXxztbOO virgile@desktop"
    # From the Raspbian duck's ~/.ssh/authorized_keys.
    "ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABgQDPcPy0g5Z7SdJZxDg/K2YdMHhFWyy8xHNAWChxs8AyIvirouhI8G2GSNF9+ZcCcJ+LxEsTEWK8eiP0dafUCDVKDIUWLSQuZnmNCC9KRrAZEqY59qPz6iINbW7WrNnqs9pbfip9D/OEflA5Uq70vKuPaC7xNdwxF2kk8/+NCRxjGgA/ravUma7L6bxCuguMS4XcJb3Cg4y2+XmQPQ1Si3MDK6aHpPoU7pKscLzGCLUcpev0q3syW2eyAOQ9BhkJJFod99K0aUSsRfQgMS6PY2QOce0XlpaqeURvDHR+5C4muTo628IeAC7xULutCDlfqU+aa96ZMjXDQQtpOBJZdaZ7iYNvYRce6ONkB4ilx6Ug9M6/InqBSCRDT43fv5BtEJYzqzc6m1kau/GFk3hQoxGOzbY3xSkTn5zFN9BGoQY9odFXY4wZN/12+yCiRScro1e2oAjYr2RRhh/J/nnZv2SdMcn+Qc7uY2A9VklS2yV8cQDy5ufmnujmjsCd+NW7HGE= vquintin@desktop"
  ];

  services.open-duck.walk = {
    # run31 (canard_walk_9) as is, the walk canard keeps for its reflexes.
    # Trained on in bdxv2's body (Open_Duck_Playground f2b4999,
    # curriculum/bdxv2_run31.toml) it lost its reversals (3% -> 13-42% falls)
    # and the full terrain (23 -> 71-98 / 180), so it isn't. In bdxv2's sim,
    # 3x the curriculum's episodes, bdxv2_walk_1's in brackets: catch steps
    # pushed standing still 15% (1%), p50 0.53 m/s (0.46); real terrain
    # 24/540 (30), all terrain 73/540 (48); sharp stops 0.1% falls (2.4%),
    # 1.2% with the IMU 60 ms late (6.5%) but 10% rocking (0); reversals 5%
    # (0%); forward 0.127 (0.113); leg torque rms 0.99 N.m (1.06). Untried on
    # the real duck: soft stops first, someone ready to catch it.
    # onnxModelPath = ./bdxv2_walk_2.onnx;

    # canard_head from scratch in bdxv2's body, the head on commands from S0,
    # the gaze 60 degrees down to 60 up (Open_Duck_Playground 8747b47: each
    # stage judged in its own noise and delays; cur_bdxhd2's S0 at 129.8M,
    # cur_bdxhd3 S1-S5, S5 failed on the terrain and sidesteps; S6-S9
    # ungated, cur_bdxhd3s6's S9 at 60.3M). In its sim: real terrain 17/180,
    # all 25/180; catch steps pushed standing still 38%, p50 0.68 m/s; stops,
    # late stops and reversals 0% falls, no rocking; head error 0.048 rad at
    # full range, falls 1.6%, moving 0.086 m/s; forward 0.103, half commands
    # 0.043, sidesteps 0.045 / 0.053; standing jitter 0.013; leg torque rms
    # 0.96 N.m. The head on its full range, as trained (S4 on). Untried on
    # the real duck: soft stops first, someone ready to catch it.
    onnxModelPath = ./bdxv2_walk_3.onnx;
    headRange = 1.0;

    # canard_walk_13 trained on in bdxv2's body (Open_Duck_Playground
    # a0ce97a, robots/bdxv2.toml: 2.130 kg, canard's bought parts, its prints
    # guessed x0.641, a camera and antenna servos in the head; B1 at 6.9M).
    # In its sim, 3x the curriculum's episodes, walk_13's in brackets: real
    # terrain 30/540 (42), all terrain 48/540 (72); sharp stops 2.4% falls,
    # 11% with the IMU 60 ms late (14%), no rocking; reversals 0%; standing
    # jitter 0.004; forward 0.112, sideways asymmetry 0.10 (0.14); leg torque
    # rms 1.06 N.m. Untried on the real duck: soft stops first, someone ready
    # to catch it. Without either, the module's default (upstream
    # BEST_WALK_ONNX_2):
    # onnxModelPath = ./bdxv2_walk_1.onnx;

    # Waveshare bus servo adapter (CH343), reachable as /dev/servohat whatever
    # ttyACM number it gets after a low-battery USB drop-out.
    servoBoard = {
      vendorId = "1a86";
      productId = "55d3";
    };

    # The IMU is upside down and turned the other way round from the Open Duck
    # Mini v2's imu_upside_down mounting: roll 180, yaw +90, checked by tilting
    # the duck nose down and left side down. Its accelerometer offsets (LSB,
    # 0.01 m/s^2) come from a sphere fit over six resting poses, measured
    # raw: a constant -1.7 m/s^2 on the sensor's y axis, which alone made the
    # standing duck read 7 degrees nose down. The sensor also reads 1.8% low on
    # every axis, which offsets can't correct (|a| = 9.63 at rest). Joint
    # offsets are not calibrated yet (find_soft_offsets).
    # The image starts the walk on boot, so it starts paused (press A / Cross
    # to start walking).
    duckConfig = lib.importJSON ./duck_config.json // { start_paused = true; };
  };
}
