# ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF:IQ3_S
llama-server:
	llama-server -hf unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_XL \
		--host 127.0.0.1 --port 9931 \
		-ngl 99 --n-cpu-moe 24 --image-min-tokens 1024 \
		-c 32768 -np 1 -fa on -ub 1024 \
		--cache-type-k q8_0 --cache-type-v q8_0 \
		-t 16 --jinja --alias qwen4-35b-a3b

# openai/qwen3.8-27b
aider:
	aider --model openai/qwen4-35b-a3b \
		--openai-api-base http://127.0.0.1:9931/v1 \
		--openai-api-key dummy \
		--no-show-model-warnings \
		--no-gitignore \
		--no-auto-commits \
		--dark-mode
