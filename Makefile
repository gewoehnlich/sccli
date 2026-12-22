# unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL 
# unsloth/Qwen3-Coder-Next-GGUF:UD-Q3_K_XL

llama-server:
	llama-server -hf unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL \
		--host 127.0.0.1 --port 9931 \
		-ngl 99 --n-cpu-moe 24 --image-min-tokens 1024 \
		-c 32768 -np 1 -fa on -ub 1024 \
		--cache-type-k q8_0 --cache-type-v q8_0 \
		-t 16 --jinja --alias qwen4-35b-a3b

aider:
	aider --model openai/qwen4-35b-a3b \
		--openai-api-base http://127.0.0.1:9931/v1 \
		--openai-api-key dummy \
		--no-show-model-warnings \
		--no-gitignore \
		--no-auto-commits \
		--dark-mode

# llama-server:
# 	llama-server -hf unsloth/Qwen3-Coder-Next-GGUF:UD-Q3_K_XL \
# 		--host 127.0.0.1 --port 9931 \
# 		--fit on --fit-target 1536 \
# 		-c 32768 -np 1 -fa on -ub 512 --load-mode none \
# 		--cache-type-k q8_0 --cache-type-v q8_0 \
# 		-t 16 --jinja --alias qwen3-coder-next \
# 		--temp 1.0 --top-p 0.95 --top-k 40 --min-p 0.01


# aider:
# 	aider --model openai/qwen3-coder-next \
# 		--openai-api-base http://127.0.0.1:9931/v1 \
# 		--openai-api-key dummy \
# 		--no-show-model-warnings \
# 		--no-gitignore \
# 		--no-auto-commits \
# 		--dark-mode
