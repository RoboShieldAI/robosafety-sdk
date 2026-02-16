from dataclasses import dataclass


@dataclass
class VelocityLimits:
    max_linear: float = 1.0
    max_angular: float = 1.0

    def clamp(self, linear: float, angular: float):
        linear = max(-self.max_linear, min(self.max_linear, linear))
        angular = max(-self.max_angular, min(self.max_angular, angular))
        return linear, angular
