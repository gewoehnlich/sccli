llama-server:
	llama-server -hf unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL \
		--host 127.0.0.1 --port 9931 \
		-ngl 99 --n-cpu-moe 24 --image-min-tokens 1024 \
		-c 65536 -np 1 -fa on -ub 1024 \
		--cache-type-k q8_0 --cache-type-v q8_0 \
		-t 16 --jinja --alias qwen4-35b-a3b
