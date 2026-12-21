from datetime import datetime

class InvalidError(Exception):
    pass

class SampleTracker:
    VALID_TRANSITIONS = {
        "received": ["processing"],
        "processing": ["completed", "failed"],
        "completed": [],
        "failed": []
    }

    def __init__(self, sample_id):
        self.sample_id = sample_id
        self._status = "received"
        self._history = [
            {
                "status": "received",
                "timestamp": datetime.now()
            }
        ]

    def transistion(self, new_status):
        allowed = self.VALID_TRANSITIONS[self._status]
        if not new_status in allowed:
            raise InvalidError('')
            return 
        self._status = new_status
        self._history.append(
            {
                "status": new_status,
                "timestamp": datetime.now()
            }
        )

    @property
    def history(self):
        return self._history

    @property
    def status(self):
        return self._status

sample = SampleTracker('123')
sample.transistion("processing")
sample.transistion("failed")
print(sample.status)
print(sample.history)
    
