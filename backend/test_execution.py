from curb.executions.docker.environment import DockerEnvironment

env = DockerEnvironment(user_id="test-user")

# Test 1: Normal command
result = env.execute("echo Hello CriSenta")
print("NORMAL:", result)

# Test 2: Non-zero exit code
result = env.execute("exit 5")
print("ERROR:", result)

# Test 3: Timeout
result = env.execute("sleep 10", timeout=2)
print("TIMEOUT:", result)

env.stop()