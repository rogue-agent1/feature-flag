#!/usr/bin/env python3
"""feature_flag - Feature flag system with percentage rollout and user targeting."""
import sys, hashlib

class FeatureFlags:
    def __init__(self):
        self.flags = {}
    def add(self, name, enabled=False, percentage=100, users=None, groups=None):
        self.flags[name] = {"enabled": enabled, "percentage": percentage,
                            "users": set(users or []), "groups": set(groups or [])}
    def is_enabled(self, name, user_id=None, group=None):
        if name not in self.flags: return False
        flag = self.flags[name]
        if not flag["enabled"]: return False
        if user_id and user_id in flag["users"]: return True
        if group and group in flag["groups"]: return True
        if flag["users"] or flag["groups"]:
            return False  # targeting enabled, user not in list
        if flag["percentage"] >= 100: return True
        if flag["percentage"] <= 0: return False
        if user_id:
            h = int(hashlib.md5(f"{name}:{user_id}".encode()).hexdigest(), 16) % 100
            return h < flag["percentage"]
        return False
    def toggle(self, name, enabled):
        if name in self.flags: self.flags[name]["enabled"] = enabled
    def all_flags(self):
        return {k: v["enabled"] for k, v in self.flags.items()}

def test():
    ff = FeatureFlags()
    ff.add("dark_mode", enabled=True)
    ff.add("beta_feature", enabled=True, percentage=50)
    ff.add("admin_only", enabled=True, users=["admin1", "admin2"])
    ff.add("disabled", enabled=False)
    assert ff.is_enabled("dark_mode")
    assert ff.is_enabled("dark_mode", user_id="anyone")
    assert not ff.is_enabled("disabled")
    assert not ff.is_enabled("nonexistent")
    assert ff.is_enabled("admin_only", user_id="admin1")
    assert not ff.is_enabled("admin_only", user_id="regular")
    # Percentage: roughly half should be enabled
    enabled_count = sum(1 for i in range(100) if ff.is_enabled("beta_feature", user_id=f"user_{i}"))
    assert 20 < enabled_count < 80
    ff.toggle("disabled", True)
    assert ff.is_enabled("disabled")
    print("feature_flag: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: feature_flag.py --test")
