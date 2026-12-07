# Camera stream firewall (anomaly A-24)

`vilib` listens on `0.0.0.0:9000` with no authentication (hard-coded in `vilib.py`).
`peewee-camera.nft` drops TCP 9000 on every interface except loopback.

Apply live (not persistent, lost at reboot):

    sudo nft -f firewall/peewee-camera.nft

Check:

    sudo nft list table inet peewee_camera

Remove:

    sudo nft delete table inet peewee_camera

Persistence (after live tests pass): copy the file to `/etc/nftables.d/peewee-camera.nft`, add
`include "/etc/nftables.d/peewee-camera.nft"` to `/etc/nftables.conf` AFTER the `flush ruleset`
line, then `sudo systemctl enable nftables`. Back up `/etc/nftables.conf` first.
