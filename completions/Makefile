build: bash/crazy-complete fish/crazy-complete.fish zsh/_crazy-complete

bash/crazy-complete: crazy-complete.yaml
	mkdir -p bash
	PYTHONPATH='..' python3 -m crazy_complete.main bash crazy-complete.yaml -o bash/crazy-complete

fish/crazy-complete.fish: crazy-complete.yaml
	mkdir -p fish
	PYTHONPATH='..' python3 -m crazy_complete.main fish crazy-complete.yaml -o fish/crazy-complete.fish

zsh/_crazy-complete: crazy-complete.yaml
	mkdir -p zsh
	PYTHONPATH='..' python3 -m crazy_complete.main zsh crazy-complete.yaml -o zsh/_crazy-complete

install: build
	install -Dm 644 bash/crazy-complete      /usr/share/bash-completion/completions/crazy-complete
	install -Dm 644 fish/crazy-complete.fish /usr/share/fish/vendor_completions.d/crazy-complete.fish
	install -Dm 644 zsh/_crazy-complete      /usr/share/zsh/site-functions/_crazy-complete

clean:
	rm -rf bash fish zsh
