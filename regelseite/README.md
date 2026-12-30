# Regelseite

Rules page for the LEGO sorting plant: decide in the browser which part goes into which box.

## Use it

The finished page is already in `../pi/web`. On the Raspberry Pi, in the folder `pi`:

```bash
python3 server.py
```

Then open `http://<name of the Pi>:8080` on any device in the home network. There is no login: everyone in that network can change the rules, so never open the port to the internet.

The desktop, mobile and Docker builds of the template do not reach the Pi yet; use the browser.

Developers: setup, structure and rules are in [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache-2.0](LICENSE)
