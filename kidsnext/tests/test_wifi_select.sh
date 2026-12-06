# shellcheck shell=bash
# mupi_wifi_select.sh against stand-ins for ip, ping, ifup/ifdown and the interface tool.
# The stand-ins keep the network state in files: addr_<if> = the interface has an address,
# reach_<if> = the router answers through it, route = the interface that carries the default route.

(
	WS="${TMP}/wifisel"
	mkdir -p "${WS}/bin" "${WS}/state"
	S="${WS}/state"
	cat > "${WS}/bin/ip" <<'FAKE'
#!/bin/bash
S="${WIFISEL_STATE}"
args=" $* "
case "${args}" in
	*" addr show dev "*)
		dev=$(sed -n 's/.* dev \([^ ]*\) .*/\1/p' <<< "${args}")
		[ -e "${S}/addr_${dev}" ] && echo "    inet 192.168.178.$(cat "${S}/addr_${dev}")/24 scope global ${dev}"
		;;
	*" route replace default via "*)
		dev=$(sed -n 's/.* dev \([^ ]*\) .*/\1/p' <<< "${args}")
		echo "${dev}" > "${S}/route"
		;;
	*" route show default dev "*)
		dev=$(sed -n 's/.* dev \([^ ]*\) .*/\1/p' <<< "${args}")
		[ "$(cat "${S}/route" 2>/dev/null)" = "${dev}" ] && echo "default via 192.168.178.1 dev ${dev}"
		;;
	*" route show default"*)
		[ -s "${S}/route" ] && echo "default via 192.168.178.1 dev $(cat "${S}/route")"
		;;
esac
exit 0
FAKE
	cat > "${WS}/bin/ping" <<'FAKE'
#!/bin/bash
while [ $# -gt 0 ]; do [ "$1" = -I ] && dev=$2; shift; done
[ -n "${dev}" ] && [ -e "${WIFISEL_STATE}/reach_${dev}" ]
FAKE
	cat > "${WS}/bin/ifup" <<'FAKE'
#!/bin/bash
echo "ifup $*" >> "${WIFISEL_STATE}/calls"
FAKE
	cat > "${WS}/bin/ifdown" <<'FAKE'
#!/bin/bash
echo "ifdown $*" >> "${WIFISEL_STATE}/calls"
dev=${*: -1}
rm -f "${WIFISEL_STATE}/addr_${dev}" "${WIFISEL_STATE}/reach_${dev}"
[ "$(cat "${WIFISEL_STATE}/route" 2>/dev/null)" = "${dev}" ] && rm -f "${WIFISEL_STATE}/route"
exit 0
FAKE
	cat > "${WS}/iface" <<'FAKE'
#!/bin/bash
case "$1" in usb) echo wlan1 ;; onboard) echo wlan0 ;; esac
FAKE
	for c in sleep pgrep pkill wpa_cli; do printf '#!/bin/bash\nexit 1\n' > "${WS}/bin/${c}"; done
	printf '#!/bin/bash\nexit 0\n' > "${WS}/bin/sleep"
	chmod +x "${WS}/bin/"* "${WS}/iface"

	run_select() {
		WIFISEL_STATE="${S}" PATH="${WS}/bin:${PATH}" \
			MUPI_WIFI_IFACE_TOOL="${WS}/iface" MUPI_WIFI_LOG="${WS}/log" MUPI_WIFI_LOCK="${WS}/lock" \
			bash "${KN}/../scripts/mupibox/mupi_wifi_select.sh"
	}
	reset_state() { rm -f "${S}"/* "${WS}/log"; }

	# 06.12.2026, mupibox-jakob: the USB adapter came up broken after a USB error at boot. dhclient took an
	# old lease and the default route went over the USB adapter, which reaches nothing; the onboard WiFi
	# worked. The box had no internet until the route was moved by hand.
	reset_state
	echo 10 > "${S}/addr_wlan1"
	echo 87 > "${S}/addr_wlan0"
	touch "${S}/reach_wlan0"
	echo wlan1 > "${S}/route"
	run_select
	eq "USB-WLAN ohne Verbindung: Standardroute geht über das eingebaute WLAN" "$(cat "${S}/route")" "wlan0"
	if grep -q "ifdown.*wlan0" "${S}/calls" 2>/dev/null; then nok "USB-WLAN ohne Verbindung: eingebautes WLAN bleibt an"; else ok "USB-WLAN ohne Verbindung: eingebautes WLAN bleibt an"; fi

	# The same, but the onboard WiFi does not reach the router either: the route is left alone
	# (nothing better to switch to).
	reset_state
	echo 10 > "${S}/addr_wlan1"
	echo 87 > "${S}/addr_wlan0"
	echo wlan1 > "${S}/route"
	run_select
	eq "beide ohne Verbindung: Route bleibt" "$(cat "${S}/route")" "wlan1"

	# Normal case: the USB adapter works - it gets the route and the onboard WiFi is taken down.
	reset_state
	echo 10 > "${S}/addr_wlan1"
	echo 87 > "${S}/addr_wlan0"
	touch "${S}/reach_wlan1" "${S}/reach_wlan0"
	echo wlan0 > "${S}/route"
	run_select
	eq "USB-WLAN verbunden: Standardroute über USB" "$(cat "${S}/route")" "wlan1"
	if grep -q "ifdown wlan0" "${S}/calls" 2>/dev/null; then ok "USB-WLAN verbunden: eingebautes WLAN wird abgeschaltet"; else nok "USB-WLAN verbunden: eingebautes WLAN wird abgeschaltet"; fi

	echo "PASS=${PASS} FAIL=${FAIL}" > "${TMP}/counts"
)
# shellcheck disable=SC1091
. "${TMP}/counts"
