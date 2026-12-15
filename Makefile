llama-server:
	llama-server -hf ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF:IQ3_S \
		--host 127.0.0.1 --port 9931 \
		-ngl 99 -c 32768 -fa on -ub 1024 \
		--cache-type-k q8_0 --cache-type-v q8_0 \
		--jinja --alias qwen3.8-27b \

aider:
	aider --model openai/qwen3.8-27b \
		--openai-api-base http://127.0.0.1:9931/v1 \
		--openai-api-key dummy \
		--no-show-model-warnings \
		--no-gitignore \
		--no-auto-commits \
		--dark-mode
