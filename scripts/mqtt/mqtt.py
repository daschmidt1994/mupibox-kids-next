#!/usr/bin/env python3
"""
License
-------
This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>
"""

__author__ = "Olaf Splitt"
__license__ = "GPLv3"
__version__ = "1.0.1"
__email__ = "splitti@mupibox.de"
__status__ = "stable"

import alsaaudio
import base64
import datetime
import fcntl
import json
import traceback
import netifaces as ni
import os
import paho.mqtt.client as mqtt
import platform
import re
import signal
import socket
import struct
import subprocess
import requests
import threading
import time

def mqtt_publish_ha():
    # Publish image
    image_data = {
        "name": "Screenshot",
        "image_topic": mqtt_topic + '/' + mqtt_clientId + '/screenshot',
        "content_type": "image/png",
        "image_encoding": "b64",
        "unique_id": mqtt_clientId + '_mupibox_screenshot',
        "device_class": "image",
        "icon": "mdi:image",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/image/" + mqtt_clientId + "_state/config", json.dumps(image_data), qos=0, retain=True)


    # Publish on/off state entity
    state_info = {
        "name": "State",
        "payload_on": "online",
        "payload_off": "offline",
        "expire_after": "300",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "unique_id": mqtt_clientId + '_mupibox_state',
        "device_class": "connectivity",
        "icon": "mdi:power",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/binary_sensor/" + mqtt_clientId + "_state/config", json.dumps(state_info), qos=0, retain=True)

    # Publish version
    play_state = {
        "name": "Current playback",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/play_text',
        "unique_id": mqtt_clientId + '_mupibox_play_text',
        "icon": "mdi:playlist-play",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_play_text/config", json.dumps(play_state), qos=0, retain=False)

    # Publish version
    version_info = {
        "name": "Version",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/version',
        "unique_id": mqtt_clientId + '_mupibox_version',
        "icon": "mdi:information",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_version/config", json.dumps(version_info), qos=0, retain=True)


    # Publish OS Info
    os_info = {
        "name": "Operating system",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/os',
        "unique_id": mqtt_clientId + '_mupibox_os',
        "icon": "mdi:penguin",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_os/config", json.dumps(os_info), qos=0, retain=True)

    # Publish Raspberry Info
    raspi_info = {
        "name": "Raspberry Pi",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/raspi',
        "unique_id": mqtt_clientId + '_mupibox_raspi',
        "icon": "mdi:raspberry-pi",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_raspi/config", json.dumps(raspi_info), qos=0, retain=True)


    # Publish CPU Temperature state entity
    temp_info = {
        "name": "CPU temperature",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/temperature',
        "unique_id": mqtt_clientId + '_mupibox_temperature',
        "device_class": "temperature",
        "unit_of_measurement": "°C",
        "suggested_display_precision": "1",
        "icon": "mdi:thermometer",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_temperature/config", json.dumps(temp_info), qos=0, retain=False)

    # Publish CPU Temperature state entity
    fan_info = {
        "name": "Fan speed",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/fan',
        "unique_id": mqtt_clientId + '_mupibox_fan',
        "unit_of_measurement": "%",
        "icon": "mdi:fan",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/fan/" + mqtt_clientId + "_fan/config", json.dumps(fan_info), qos=0, retain=False)


    # Publish Hostname
    hostname_info = {
        "name": "Hostname",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/hostname',
        "unique_id": mqtt_clientId + '_mupibox_hostname',
        "icon": "mdi:dns",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_hostname/config", json.dumps(hostname_info), qos=0, retain=True)

    # Publish IP
    ip_info = {
        "name": "IP-Address",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/ip',
        "unique_id": mqtt_clientId + '_mupibox_ip',
        "icon": "mdi:ip",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_ip/config", json.dumps(ip_info), qos=0, retain=True)

    # Publish URL Admininterface
    admininterface_info = {
        "name": "Admininterface",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/admininterface',
        "unique_id": mqtt_clientId + '_mupibox_admininterface',
        "icon": "mdi:web",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_admininterface/config", json.dumps(admininterface_info), qos=0, retain=True)


    # Publish Play Button
    play_button = {
        "name": "Play",
        "availability_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "unique_id": mqtt_clientId + '_mupibox_play',
        "command_template": "play",
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/play/set',
        "icon": "mdi:play",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/button/" + mqtt_clientId + "_play/config", json.dumps(play_button), qos=0, retain=False)

    # Publish Pause Button
    pause_button = {
        "name": "Pause",
        "availability_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "unique_id": mqtt_clientId + '_mupibox_pause',
        "command_template": "pause",
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/pause/set',
        "icon": "mdi:pause",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/button/" + mqtt_clientId + "_pause/config", json.dumps(pause_button), qos=0, retain=False)

    # Publish Screenshot Button
    take_screenshot = {
        "name": "Take screenshot",
        "availability_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "unique_id": mqtt_clientId + '_mupibox_take_screenshot',
        "command_template": "take_screenshot",
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/take_screenshot/set',
        "icon": "mdi:monitor-screenshot",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/button/" + mqtt_clientId + "_take_screenshot/config", json.dumps(take_screenshot), qos=0, retain=False)

    # Publish Shutdown Button
    power_button = {
        "name": "Shutdown",
        "availability_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "unique_id": mqtt_clientId + '_mupibox_power',
        "command_template": "shutdown",
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/power/set',
        "icon": "mdi:power",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/button/" + mqtt_clientId + "_power/config", json.dumps(power_button), qos=0, retain=False)

    reboot_button = {
        "name": "Reboot",
        "availability_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "command_template": "reboot",
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/reboot/set',
        "unique_id": mqtt_clientId + '_mupibox_reboot',
        "topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "icon": "mdi:power",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/button/" + mqtt_clientId + "_reboot/config", json.dumps(reboot_button), qos=0, retain=False)


    # Publish Architecture
    architecture_info = {
        "name": "Architecture",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/architecture',
        "unique_id": mqtt_clientId + '_mupibox_architecture',
        "icon": "mdi:cpu-64-bit",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_architecture/config", json.dumps(architecture_info), qos=0, retain=False)

    # Publish MAC
    mac_info = {
        "name": "MAC-Address",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/mac',
        "unique_id": mqtt_clientId + '_mupibox_mac',
        "icon": "mdi:network-pos",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_mac/config", json.dumps(mac_info), qos=0, retain=True)

    # Publish Volume
    volume_info = {
        "name": "Volume",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/volume',
        "unique_id": mqtt_clientId + '_mupibox_volume',
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/volume/set',
        "availability_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
        "unit_of_measurement": "%",
        "value_template": "{{ value|int }}",
        "icon": "mdi:volume-high",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/number/" + mqtt_clientId + "_volume/config", json.dumps(volume_info), qos=0)

    # KN: sleep timer, stop/next/previous, hearing protection and the display (on_message below)
    def entity(component, key, name, icon, **extra):
        info = {
            "name": name,
            "unique_id": mqtt_clientId + '_mupibox_' + key,
            "availability_topic": mqtt_topic + '/' + mqtt_clientId + '/state',
            "icon": icon,
            "platform": "mqtt",
            "device": {
                "identifiers": mqtt_clientId + "_mupibox",
                "name": mqtt_name,
                "manufacturer": "MuPiBox.de",
                "model": "Your MuPiBox: " + mupi_host,
                "sw_version": mupi_version,
                "configuration_url":"http://" + mupi_host
            }
        }
        info.update(extra)
        client.publish(mqtt_ha_topic + "/" + component + "/" + mqtt_clientId + "_" + key + "/config", json.dumps(info), qos=0, retain=True)

    base = mqtt_topic + '/' + mqtt_clientId + '/'
    entity("number", "sleep_timer", "Sleep timer", "mdi:timer-sand", state_topic=base + 'sleep_timer',
           command_topic=base + 'sleep_timer/set', min=0, max=720, step=5, mode="box", unit_of_measurement="min")
    entity("sensor", "sleep_timer_ends", "Sleep timer ends", "mdi:power-sleep", state_topic=base + 'sleep_timer_ends',
           device_class="timestamp", value_template="{{ value if value else None }}")
    for key, name, icon in (('stop', 'Stop', 'mdi:stop'), ('next', 'Next', 'mdi:skip-next'), ('previous', 'Previous', 'mdi:skip-previous')):
        entity("button", key, name, icon, command_topic=base + key + '/set', command_template=key)
    entity("number", "max_volume", "Maximum volume", "mdi:ear-hearing", state_topic=base + 'max_volume',
           command_topic=base + 'max_volume/set', min=10, max=100, step=1, unit_of_measurement="%")
    entity("switch", "display", "Display", "mdi:monitor", state_topic=base + 'display', command_topic=base + 'display/set',
           payload_on="ON", payload_off="OFF")

    # Publish SSID
    ssid_info = {
        "name": "WIFI SSID",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/ssid',
        "unique_id": mqtt_clientId + '_mupibox_ssid',
        "icon": "mdi:wifi",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_ssid/config", json.dumps(ssid_info), qos=0, retain=False)

    # Publish WIFI SIGNAL STRENGTH
    signal_strength_info = {
        "name": "WIFI signal strength",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/signal_strength',
        "unique_id": mqtt_clientId + '_mupibox_signal_strength',
        "icon": "mdi:wifi",
        "unit_of_measurement": "dBm",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_signal_strength/config", json.dumps(signal_strength_info), qos=0, retain=False)

    # Publish WIFI SIGNAL QUALITY
    signal_quality_info = {
        "name": "WIFI signal quality",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/signal_quality',
        "unique_id": mqtt_clientId + '_mupibox_signal_quality',
        "icon": "mdi:wifi",
        "unit_of_measurement": "%",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_signal_quality/config", json.dumps(signal_quality_info), qos=0, retain=False)

    # Publish HAT bat_type
    bat_type_info = {
        "name": "HAT battery type",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/bat_type',
        "unique_id": mqtt_clientId + '_mupibox_bat_type',
        "icon": "mdi:battery",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_bat_type/config", json.dumps(bat_type_info), qos=0)


    # Publish HAT bat_stat
    bat_stat_info = {
        "name": "HAT battery status",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/bat_stat',
        "unique_id": mqtt_clientId + '_mupibox_bat_stat',
        "icon": "mdi:battery",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_bat_stat/config", json.dumps(bat_stat_info), qos=0)


    # Publish HAT bat_soc
    bat_soc_info = {
        "name": "HAT battery level",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/bat_soc',
        "unique_id": mqtt_clientId + '_mupibox_bat_soc',
        "device_class": "battery",
        "icon": "mdi:battery",
        "unit_of_measurement": "%",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_bat_soc/config", json.dumps(bat_soc_info), qos=0, retain=True)


    hat_temp_info = {
        "name": "HAT temperature",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/hat_temp',
        "unique_id": mqtt_clientId + '_mupibox_hat_temp',
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/hat_temp/set',
        "device_class": "temperature",
        "unit_of_measurement": "°C",
        "suggested_display_precision": "1",
        "icon": "mdi:thermometer",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_hat_temp/config", json.dumps(hat_temp_info), qos=0)

    BatteryConnected_info = {
        "name": "HAT Battery connected",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/battery_connected',
        "unique_id": mqtt_clientId + '_mupibox_battery_connected',
        "value_template": "{{ value|int }}",
        "icon": "mdi:battery",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_battery_connected/config", json.dumps(BatteryConnected_info), qos=0)

    ibus_info = {
        "name": "HAT Ibus (charger)",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/ibus',
        "unique_id": mqtt_clientId + '_mupibox_ibus',
        "unit_of_measurement": "mA",
        "value_template": "{{ value|int }}",
        "icon": "mdi:usb-c-port",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_ibus/config", json.dumps(ibus_info), qos=0)


    ibat_info = {
        "name": "HAT Ibat (charge to battery)",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/ibat',
        "unique_id": mqtt_clientId + '_mupibox_ibat',
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/ibat/set',
        "unit_of_measurement": "mA",
        "value_template": "{{ value|int }}",
        "icon": "mdi:battery-charging-50",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_ibat/config", json.dumps(ibat_info), qos=0)


    vbus_info = {
        "name": "HAT Vbus (charger)",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/vbus',
        "unique_id": mqtt_clientId + '_mupibox_vbus',
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/vbus/set',
        "unit_of_measurement": "mV",
        "value_template": "{{ value|int }}",
        "icon": "mdi:usb-c-port",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_vbus/config", json.dumps(vbus_info), qos=0)


    # Publish HAT vbat
    vbat_info = {
        "name": "HAT Vbat (battery)",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/vbat',
        "unique_id": mqtt_clientId + '_mupibox_vbat',
        "command_topic": mqtt_topic + '/' + mqtt_clientId + '/vbat/set',
        "unit_of_measurement": "mV",
        "value_template": "{{ value|int }}",
        "icon": "mdi:battery",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_vbat/config", json.dumps(vbat_info), qos=0)


    # Publish HAT charger status
    charger_status_info = {
        "name": "HAT charger status",
        "state_topic": mqtt_topic + '/' + mqtt_clientId + '/charger_status',
        "unique_id": mqtt_clientId + '_mupibox_charger_status',
        "icon": "mdi:battery",
        "platform": "mqtt",
        "device": {
            "identifiers": mqtt_clientId + "_mupibox",
            "name": mqtt_name,
            "manufacturer": "MuPiBox.de",
            "model": "Your MuPiBox: " + mupi_host,
            "sw_version": mupi_version,
            "configuration_url":"http://" + mupi_host
        }
    }
    client.publish(mqtt_ha_topic + "/sensor/" + mqtt_clientId + "_charger_status/config", json.dumps(charger_status_info), qos=0)



def wifi_interface():
    # the WiFi adapter in use (a USB adapter if there is one, else the onboard one)
    try:
        name = subprocess.check_output(['/usr/local/bin/mupibox/mupi_wifi_iface.sh']).decode('utf-8').strip()
        return name if name else 'wlan0'
    except Exception:
        return 'wlan0'


def get_ip_address(interface):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        ip_address = socket.inet_ntoa(fcntl.ioctl(
            s.fileno(),
            0x8915,  # SIOCGIFADDR
            struct.pack('256s', interface[:15].encode())
        )[20:24])
        return ip_address
    except Exception as e:
        print("Exception: ", e)
        return None

# KN: the box's fixed facts, retained: sent once at the connection and not kept, they were lost whenever Home
# Assistant was not listening at that moment (just after the discovery, a restart of HA) - "Unbekannt" for hostname,
# IP, MAC, system, Pi and version. Sent again every 10 minutes from the main loop (the IP may change).
def route_address():
    """The address and adapter the box reaches its network through now (the default route): right after the start the
    onboard WiFi has an address for a moment until the USB adapter takes over, and that one was sent."""
    ip = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('192.0.2.1', 9))  # (no packet is sent: only the route is chosen)
        ip = s.getsockname()[0]
        s.close()
    except OSError:
        pass
    if ip:
        for iface in ni.interfaces():
            if any(a.get('addr') == ip for a in ni.ifaddresses(iface).get(ni.AF_INET, [])):
                return ip, iface
    iface = wifi_interface()
    return get_ip_address(iface), iface


# (the address sent last: the main loop sends anew when the box's address is another one now)
systeminfo_ip = None


def mqtt_systeminfo():
    global systeminfo_ip

    def put(key, value):
        if value is None:
            return
        client.publish(mqtt_topic + '/' + mqtt_clientId + '/' + key, str(value).replace('\x00', '').strip(), qos=0, retain=True)

    try:
        with open('/etc/os-release', 'r') as file:
            match = re.search(r'PRETTY_NAME="(.+?)"', file.read())
        put('os', match.group(1) if match else None)
    except OSError:
        pass
    try:
        with open('/sys/firmware/devicetree/base/model', 'r') as file:
            put('raspi', file.read())
    except OSError:
        pass
    put('hostname', socket.gethostname())
    ip, iface = route_address()
    systeminfo_ip = ip
    put('ip', ip)
    put('architecture', platform.machine())
    put('mac', get_mac_address(iface))
    put('version', mupi_version)
    if ip:
        put('admininterface', 'http://' + ip + '/app/')

# Callback function for when the client receives a CONNACK response from the server - at the first connection and at
# every one after the broker was gone (restarted, the network lost): the subscriptions, the Home Assistant discovery
# and "online" again each time. They were set once at the start: after a reconnect the box sent its values on, but no
# command (power, volume, play, pause, screenshot) reached it any more.
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker with result code: " + str(rc), flush=True)
    if rc != 0:
        return
    for command in ('power', 'volume', 'reboot', 'pause', 'play', 'take_screenshot', 'stop', 'next', 'previous', 'sleep_timer', 'max_volume', 'display'):
        client.subscribe(mqtt_topic + '/' + mqtt_clientId + '/' + command + '/set')
    try:
        if mqtt_ha_active:
            mqtt_publish_ha()
        mqtt_systeminfo()
    except Exception as e:
        print(f"Publishing after the connection failed: {e!r}", flush=True)
    client.publish(mqtt_topic + '/' + mqtt_clientId + '/state', "online", qos=0)
    client.publish(mqtt_topic + '/' + mqtt_clientId + '/power', "on", qos=0)
    client.publish(mqtt_topic + '/' + mqtt_clientId + '/reboot', "off", qos=0)

# Callback function for when the client is disconnected from the broker. Paho's network thread (loop_start) connects
# again by itself (reconnect_delay_set below); "offline" comes from the broker as the last will - published here it
# never got out, the connection was gone. The reconnect done here by hand, in paho's own thread with a sleep, held
# that thread and ran into paho's own one.
def on_disconnect(client, userdata, rc):
    print("Disconnected from MQTT broker with result code: " + str(rc), flush=True)


def playback_info():
    url = 'http://127.0.0.1:5005/state'
    state = requests.get(url, timeout=5).json()
    return state

def player_active():
    output = subprocess.check_output(["head", "-n1", playerstate], universal_newlines=True)
    if output.strip() == "play":
        return True
    else:
        return False

def get_cputemp():
    cpu_temp = subprocess.check_output(["vcgencmd", "measure_temp"]).decode("utf-8")
    temp = cpu_temp.strip().split('=')[1].strip("'C") #.replace('.', ',')
    return temp

def get_wifi():
    #ssid = subprocess.check_output(["iwgetid", "-r"]).decode("utf-8")
    try:
        result = subprocess.check_output(['iwconfig', wifi_interface()], universal_newlines=True)
        ssid_match = re.search(r'ESSID:"(.+?)"', result)
        ssid = ssid_match.group(1) if ssid_match else None
        signal_strength_match = re.search(r'Signal level=(-\d+)', result)
        signal_strength = int(signal_strength_match.group(1)) if signal_strength_match else None
        signal_quality = int(subprocess.check_output("sudo iwconfig " + wifi_interface() + " | awk '/Link Quality/{split($2,a,\"=|/\");print int((a[2]/a[3])*100)\"\"}' | tr -d '%'", shell=True))

        return ssid, signal_strength, signal_quality
    except subprocess.CalledProcessError as e:
        print("Command error iwconfig:", e)
        return None, None, None

def get_volume():
    mixer = alsaaudio.Mixer()
    volume = mixer.getvolume()[0]
    return volume

def get_mac_address(interface):
    try:
        mac = ni.ifaddresses(interface)[ni.AF_LINK][0]['addr']
        return mac
    except ValueError:
        return None

def get_fan():
    try:
        with open(fan) as file:
            fan_data = json.load(file)
        return int(fan_data["speed"])
    except:
        return None

def get_mupihat():
    try:
        with open(mupihat) as file:
            mupihat_data = json.load(file)
        return mupihat_data["Charger_Status"], mupihat_data["Vbat"], mupihat_data["Vbus"], mupihat_data["Ibat"], mupihat_data["IBus"], mupihat_data["Temp"], mupihat_data["Bat_SOC"].replace("%", ""), mupihat_data["Bat_Stat"], mupihat_data["Bat_Type"], mupihat_data["BatteryConnected"]
    except:
        return None, None, None, None, None, None, None, None, None, None

def send_play_information():
    try:
        global previous_content_local, previous_content_state, previous_content_episode
        url = 'http://127.0.0.1:5005/local'
        local = requests.get(url, timeout=5).json()
        url = 'http://127.0.0.1:5005/state'
        state = requests.get(url, timeout=5).json()
        url = 'http://127.0.0.1:5005/episode'
        episode = requests.get(url, timeout=5).json()
        play_text = ""

        if local and state:
            if local != previous_content_local or state != previous_content_state:
                if local['currentPlayer'] == "spotify":
                    #currently_playing_type = state['currently_playing_type']
                    if state['currently_playing_type'] == 'episode':
                        url = 'http://127.0.0.1:5005/episode'
                        episode = requests.get(url, timeout=5).json()
                        play_text = episode['show']['name'] + "\n" + episode['name']
                    else:
                        play_text = state['item']['album']['name'] + "\n" + state['item']['name'] + "\nTrack: " + str(state['item']['track_number']) + "/" + str(state['item']['album']['total_tracks'])
                elif local['currentType'] == "local" and local['playing']:
                    play_text = local['album'] + "\n" + local['currentTrackname'] + "\nTrack: " + str(local['currentTracknr']) + "/" + str(local['totalTracks'])
                elif local['currentType'] == "radio" and local['playing']:
                    with open(data) as f:
                        data_json = json.load(f)
                    for media in data_json:
                        if media.get('id') == local['currentTrackname']:
                            play_text = media.get('title')
                            break
                previous_content_local = local
                previous_content_state = state
                screenshot = get_screenshot()
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/screenshot', screenshot, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/play_text', play_text, qos=0)
    except Exception as e:
        print("Exception: ", e)
 #       return None, None, None, None, None, None, None, None, None, None

# KN: what the display shows, read from its framebuffer (the X server draws into /dev/fb0): scrot gave a black
# picture on the box, and it ran every 5 s whether a picture was wanted or not. scrot only as a fallback.
def get_screenshot():
    try:
        from io import BytesIO
        from PIL import Image
        base = '/sys/class/graphics/fb0/'
        with open(base + 'virtual_size') as f:
            width, height = (int(v) for v in f.read().strip().split(','))
        with open(base + 'bits_per_pixel') as f:
            bpp = int(f.read().strip())
        with open(base + 'stride') as f:
            stride = int(f.read().strip())
        with open('/dev/fb0', 'rb') as f:
            raw = f.read(stride * height)
        mode = {32: 'BGRX', 16: 'BGR;16'}[bpp]
        img = Image.frombuffer('RGB', (width, height), raw, 'raw', mode, stride, 1)
        out = BytesIO()
        img.save(out, format='PNG', optimize=True)
        return base64.b64encode(out.getvalue()).decode('utf-8')
    except Exception as e:
        print("Screenshot from the framebuffer failed, trying scrot: ", e, flush=True)
    try:
        subprocess.run(["rm", "-f", "/tmp/mqtt_screen.png"])
        subprocess.run(["sudo", "-H", "-u", "dietpi", "bash", "-c", "DISPLAY=:0 scrot /tmp/mqtt_screen.png"], timeout=15)
        with open("/tmp/mqtt_screen.png", "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except Exception as e:
        print("Exception: ", e)
        return None


SLEEP_TIMER = '/usr/local/bin/mupibox/sleep_timer.sh'


# KN: the box's one power-off timer, the same the app, Telegram and Home Assistant set (sleep_timer.sh)
def sleep_timer_state():
    try:
        out = subprocess.run([SLEEP_TIMER, 'status'], capture_output=True, text=True, timeout=10).stdout
        return json.loads(out)
    except Exception:
        return None


def publish_sleep_timer():
    state = sleep_timer_state()
    if state is None:
        return
    # (whole minutes, rounded up: 1 min still shows until the end)
    client.publish(mqtt_topic + '/' + mqtt_clientId + '/sleep_timer', (int(state.get('remaining_s') or 0) + 59) // 60, qos=0, retain=True)
    client.publish(mqtt_topic + '/' + mqtt_clientId + '/sleep_timer_ends', state.get('ends_at') or '', qos=0, retain=True)


def set_sleep_timer(minutes):
    # (the script waits until an old countdown has ended - not in paho's thread)
    args = ['stop'] if minutes == 0 else ['start', str(minutes * 60)]
    r = subprocess.run([SLEEP_TIMER] + args, capture_output=True, text=True, timeout=120)
    print("Sleep timer: " + (str(minutes) + " min" if minutes else "stopped") + " (exit " + str(r.returncode) + ")", flush=True)
    publish_sleep_timer()


# the hearing protection as saved now (the app changes it while this runs - jsonconfig is read once at the start)
def max_volume():
    try:
        with open(config) as file:
            return int(json.load(file)['mupibox'].get('maxVolume', 100))
    except (OSError, KeyError, TypeError, ValueError):
        return 100


def xset(*args):
    return subprocess.run(['sudo', '-u', 'dietpi', 'env', 'DISPLAY=:0', 'XAUTHORITY=/home/dietpi/.Xauthority', 'xset'] + list(args),
                          capture_output=True, text=True, timeout=5)


def display_on():
    try:
        return 'Monitor is Off' not in xset('q').stdout
    except Exception:
        return True


def on_message(client, userdata, msg):
    #print("Topic: " + msg.topic)
    #print("Message: " + str(msg.payload.decode("utf-8")))
    if msg.topic == mqtt_topic + '/' + mqtt_clientId + '/reboot/set' and str(msg.payload.decode("utf-8")) == "reboot":
        print("Button: reboot")
        os.system("reboot")
    if msg.topic == mqtt_topic + '/' + mqtt_clientId + '/power/set' and str(msg.payload.decode("utf-8")) == "shutdown":
        print("Button: shutdown")
        os.system("/usr/local/bin/mupibox/./mupi_shutdown.sh")
        os.system("poweroff")
    if msg.topic == mqtt_topic + '/' + mqtt_clientId + '/volume/set':
        # The payload used to go straight into os.system() (shell injection as root) and could also
        # exceed the configured maximum volume. Parse it as a number and clamp it.
        try:
            volume = int(float(msg.payload.decode("utf-8").strip()))
        except ValueError:
            print("Volume: ignoring invalid value")
            return
        volume = max(0, min(volume, max_volume()))
        print("Volume: " + str(volume) + "%")
        subprocess.run(["/usr/bin/pactl", "set-sink-volume", "@DEFAULT_SINK@", str(volume) + "%"], check=False)
    if msg.topic == mqtt_topic + '/' + mqtt_clientId + '/pause/set' and str(msg.payload.decode("utf-8")) == "pause":
        print("Button: pause")
        url = 'http://127.0.0.1:5005/pause'
        requests.get(url, timeout=5)
    if msg.topic == mqtt_topic + '/' + mqtt_clientId + '/play/set' and str(msg.payload.decode("utf-8")) == "play":
        print("Button: play")
        url = 'http://127.0.0.1:5005/play'
        requests.get(url, timeout=5)
    if msg.topic == mqtt_topic + '/' + mqtt_clientId + '/take_screenshot/set' and str(msg.payload.decode("utf-8")) == "take_screenshot":
        screenshot = get_screenshot()
        client.publish(mqtt_topic + '/' + mqtt_clientId + '/screenshot', screenshot, qos=0)
    payload = msg.payload.decode("utf-8").strip()
    base = mqtt_topic + '/' + mqtt_clientId + '/'
    for command in ('stop', 'next', 'previous'):
        if msg.topic == base + command + '/set' and payload == command:
            print("Button: " + command)
            requests.get('http://127.0.0.1:5005/' + command + '?src=mqtt', timeout=5)
    if msg.topic == base + 'sleep_timer/set':
        try:
            minutes = int(float(payload))
        except ValueError:
            print("Sleep timer: ignoring invalid value")
            return
        if 0 <= minutes <= 720:
            threading.Thread(target=set_sleep_timer, args=(minutes,), daemon=True).start()
    if msg.topic == base + 'max_volume/set':
        try:
            value = int(float(payload))
        except ValueError:
            print("Maximum volume: ignoring invalid value")
            return
        # (through the app's server: it saves the config and lowers what plays louder)
        r = requests.post('http://127.0.0.1:8200/api/mqtt/max-volume', json={'value': value}, timeout=10)
        print("Maximum volume: " + str(value) + "% (" + str(r.status_code) + ")", flush=True)
        client.publish(base + 'max_volume', max_volume(), qos=0, retain=True)
    if msg.topic == base + 'display/set' and payload in ('ON', 'OFF'):
        if payload == 'ON':
            xset('dpms', 'force', 'on')
            xset('s', 'reset')
        else:
            xset('dpms', 'force', 'off')
        print("Display: " + payload, flush=True)
        client.publish(base + 'display', payload, qos=0, retain=True)

def check_server_availability(host, port, retry_interval):
    while True:
        try:
            with socket.create_connection((host, port), timeout=5) as sock:
                print(f"Server {host}:{port} ist erreichbar.")
                return True
        except (socket.timeout, socket.error) as e:
            print(f"Server {host}:{port} ist nicht erreichbar. Fehler: {e}")
            print(f"Erneuter Versuch in {retry_interval} Sekunden...")
            time.sleep(retry_interval)

def handle_shutdown(signum, frame):
    # Only leaves the main loop - stop_client() does the rest, from main()'s finally. The signal interrupts the main
    # thread wherever it is (e.g. inside client.publish()); paho calls (loop_stop, publish) from inside the handler can
    # wait on paho's own thread and locks. Once, stopping the service took 70 s on a box (ended by the broker's
    # keep-alive timeout, rc 16) and held up the whole power-off - the box seemed not to switch off. The exact hang
    # could not be reproduced; TimeoutStopSec=10 in mupi_mqtt.service is the guarantee, this keeps the handler minimal.
    # (was "Exception in main loop: {e}" - a signal handler has no e: NameError while shutting down)
    print(f"Signal {signum} received. Service will be stopped...", flush=True)
    raise SystemExit(0)


def stop_client():
    # The goodbye to the broker and the end of paho's thread, once the main loop has been left (see handle_shutdown).
    try:
        client.publish(mqtt_topic + '/' + mqtt_clientId + '/state', "offline", qos=0)
        client.disconnect()
    except Exception as e:
        print(f"Saying goodbye to the broker: {e!r}", flush=True)
    client.loop_stop()

###############################################################################################################

def main():
    global running

    signal.signal(signal.SIGINT, handle_shutdown)  # Strg+C
    signal.signal(signal.SIGTERM, handle_shutdown)  # service stop

    global pid, config, playerstate, fan, mupihat, data, jsonconfig, previous_content_local, previous_content_state, mqtt_name
    global mqtt_topic, mqtt_clientId, mqtt_active, mqtt_broker, mqtt_port, mqtt_username, mqtt_password, mqtt_refresh, mqtt_refreshIdle
    global mqtt_timeout, mqtt_debug, mqtt_ha_topic, mqtt_ha_active, mupi_version, mupi_host 

#    pid = os.getpid()
#    with open("/run/mupi_mqtt.pid", "w") as pid_file:
#        pid_file.write(str(pid))

    config = "/etc/mupibox/mupiboxconfig.json"
    playerstate = "/tmp/playerstate"
    fan = "/tmp/fan.json"
    mupihat = "/tmp/mupihat.json"
    data = "/home/dietpi/.mupibox/Sonos-Kids-Controller-master/server/config/data.json"

    # Load MQTT configuration from JSON file
    with open(config) as file:
        jsonconfig = json.load(file)

    previous_content_local = ""
    previous_content_state = ""

    # Extract MQTT configuration parameters
    mqtt_name = jsonconfig['mqtt']['name']
    mqtt_topic = jsonconfig['mqtt']['topic'] + "/" + jsonconfig['mqtt']['clientId']
    mqtt_clientId = jsonconfig['mqtt']['clientId']
    mqtt_active = jsonconfig['mqtt']['active']
    mqtt_broker = jsonconfig['mqtt']['broker']
    mqtt_port = int(jsonconfig['mqtt']['port'])
    mqtt_username = jsonconfig['mqtt']['username']
    mqtt_password = jsonconfig['mqtt']['password']
    mqtt_refresh = int(jsonconfig['mqtt']['refresh'])
    mqtt_refreshIdle = int(jsonconfig['mqtt']['refreshIdle'])
    mqtt_timeout = int(jsonconfig['mqtt']['timeout'])
    mqtt_debug = jsonconfig['mqtt']['debug']
    mqtt_ha_topic = jsonconfig['mqtt']['ha_topic']
    mqtt_ha_active = jsonconfig['mqtt']['ha_active']
    mupi_version = jsonconfig['mupibox']['version']
    mupi_host = jsonconfig['mupibox']['host']
    
    
    # Check MQTT Broker online state
    if check_server_availability(mqtt_broker,mqtt_port,mqtt_refresh):

        global client

        # Create an MQTT client instance
        client = mqtt.Client()

        # Set the username and password for the MQTT connection if they are provided
        if mqtt_username and mqtt_password:
                client.username_pw_set(mqtt_username, mqtt_password)

        # Set the callback functions
        client.on_connect = on_connect
        client.on_disconnect = on_disconnect
        client.on_message = on_message
        #mqtt_topics = (mqtt_topic + '/' + mqtt_clientId + '/'), (mqtt_ha_topic + "/switch/" + mqtt_clientId + "_state/")

        # "offline" from the broker itself when the box is gone without a goodbye (power cut, network lost)
        client.will_set(mqtt_topic + '/' + mqtt_clientId + '/state', "offline", qos=0)
        # (paho connects again by itself after a lost connection: at first after a second, then up to a minute)
        client.reconnect_delay_set(min_delay=1, max_delay=60)

        # Connect to the MQTT broker - the subscriptions, the discovery and "online" follow in on_connect
        client.connect(mqtt_broker, mqtt_port, mqtt_timeout)
        client.loop_start()

        # One failed round (a file being rewritten, the broker gone for a moment, a value that does not parse) is logged
        # with its cause and the next round follows - before, the handler printed an undefined signum: every error ended
        # the service with a NameError that hid it (issue #154). Paho's own thread reconnects to the broker.
        systeminfo_at = time.monotonic()
        try:
            main_loop(systeminfo_at)
        finally:
            stop_client()


def main_loop(systeminfo_at):
        while True:
            try:
                ssid, signal_strength, signal_quality = get_wifi()
                charger_status, vbat, vbus, ibat, ibus, temp, bat_soc, bat_stat, bat_type, battery_connected = get_mupihat()

                client.publish(mqtt_topic + '/' + mqtt_clientId + '/state', "online", qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/temperature', float(get_cputemp()), qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/volume', int(get_volume()), qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/ssid', ssid, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/signal_strength', signal_strength, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/signal_quality', signal_quality, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/fan', get_fan(), qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/charger_status', charger_status, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/vbat', vbat, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/vbus', vbus, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/ibat', ibat, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/ibus', ibus, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/hat_temp', temp, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/bat_soc', bat_soc, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/bat_stat', bat_stat, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/bat_type', bat_type, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/battery_connected', battery_connected, qos=0)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/max_volume', max_volume(), qos=0, retain=True)
                client.publish(mqtt_topic + '/' + mqtt_clientId + '/display', 'ON' if display_on() else 'OFF', qos=0, retain=True)
                publish_sleep_timer()
                send_play_information()
                # (again every 10 minutes, and at once when the address changed - the USB adapter taking over)
                if time.monotonic() - systeminfo_at > 600 or route_address()[0] != systeminfo_ip:
                    systeminfo_at = time.monotonic()
                    mqtt_systeminfo()

                if player_active():
                    sleeptime = mqtt_refresh
                    test = playback_info()
                else:
                    sleeptime = mqtt_refreshIdle
                time.sleep(sleeptime)
            except Exception as e:
                print(f"Exception in main loop: {e!r}", flush=True)
                traceback.print_exc()
                time.sleep(10)


if __name__ == "__main__":
    main()