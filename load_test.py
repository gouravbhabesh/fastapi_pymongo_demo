from locust import HttpUser, task, between

class FastAPITest(HttpUser):
    wait_time = between(0.1, 0.3)  # simulate human-like pacing

    # Comment out sync_test to run async_test
    @task
    def sync_test(self):
        self.client.get("/users_sync")

    # Comment out async_test to run sync_test
    @task
    def async_test(self):
        self.client.get("/users_async")
