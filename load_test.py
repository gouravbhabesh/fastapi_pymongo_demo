from locust import HttpUser, task, between, constant

class FastAPITest(HttpUser):
    wait_time = between(1, 2)  # simulate human-like pacing

    # Comment out sync_test to run async_test
    #@task
    #def sync_test(self):
    #    self.client.get("/users_sync")

    # Comment out async_test to run sync_test
    #@task
    #def async_test(self):
    #   self.client.get("/users_async")

    @task
    def sync_test(self):
        self.client.get("/complex_sync")

    #@task
    #def async_test(self):
    #    self.client.get("/complex_async")
