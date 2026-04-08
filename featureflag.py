import hashlib
import copy


class FeatureFlag:
    def __init__(self, name):
        self.name = name
        self.enabled_users = set()
        self.disabled_regions = set()
        self.rollout = 0
        self.history = []
    
    def snapshot(self):
        return {
            "enabled_users": copy.deepcopy(self.enabled_users),
            "disabled_regions": copy.deepcopy(self.disabled_regions),
            "rollout": self.rollout,
        }
    
    def restore(self, state):
        self.enabled_users = state["enabled_users"]
        self.disabled_regions = state["disabled_regions"]
        self.rollout = state["rollout"]

class FeatureFlagManager:
    def __init__(self):
        self.flags = {}
    
    def create_flag(self, name):
        if name in self.flags:
            raise ValueError(f"Feature flag '{name}' already exists.")
        self.flags[name] = FeatureFlag(name)
    
    def enable(self, name, user_id):
        flag = self.flags[name]
        flag.enabled_users.add(user_id)
        flag.history.append(flag.snapshot())
    
    def disable(self, name, region):
        flag = self.flags[name]
        flag.disabled_regions.add(region)
        flag.history.append(flag.snapshot())
    
    def rollout(self, name, percentage):
        if percentage < 0 or percentage > 100:
            raise ValueError("Percentage must be between 0 and 100.")
        flag = self.flags[name]
        flag.rollout = percentage
        flag.history.append(flag.snapshot())

    def evaluate(self, name, user_id, region):
        flag = self.flags[name]
        if user_id in flag.enabled_users:
            return True
        if region in flag.disabled_regions:
            return False
        # calculate percentage
        return self._is_user_in_rollout(name, user_id, flag.rollout)
    
    
    def list_flags(self):
        result = {}
        for name, flag in self.flags.items():
            result[name] = {
                "enabled_users": list(flag.enabled_users),
                "disabled_users": list(flag.disabled_regions),
                "rollout": flag.rollout
            }
        return result
    
    def rollback(self, name):
        flag = self.flags[name]
        if flag.history:
            last_state = flag.history.pop()
            flag.restore(last_state)
    
        
    def flush(self):
        self.flag.clear()

    def _is_user_in_rollout(self, name, user_id, percentage):
        key = f"{name}:{user_id}"
        hash_value = int(hashlib.md5(key.encode()).hexdigest(), 16)
        bucket = hash_value % 100
        return bucket < percentage


if __name__ == "__main__":

    manager = FeatureFlagManager()

    manager.create_flag("new_feature")

    manager.enable("new_feature", "user1")

    manager.disable("new_feature", "IN")
    # keeping rollout percentage 30
    manager.rollout("new_feature", 30)

    print("user1: IN", manager.evaluate("new_feature", "user1", "IN"))
    print("user2: IN", manager.evaluate("new_feature", "user_2", "IN"))
    # hash value will be less than 30.
    print("user3: UK", manager.evaluate("new_feature", "user_3", "UK"))

    print("list flags", manager.list_flags())