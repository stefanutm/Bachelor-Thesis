def incident_cost(response: float, recovery: float, downtime: float, business_loss: float) -> float:
    values = (response, recovery, downtime, business_loss)
    if any(value < 0 for value in values):
        raise ValueError("Costs must be non-negative")
    return round(sum(values), 2)


def ale(single_loss_expectancy: float, annual_rate_of_occurrence: float) -> float:
    if single_loss_expectancy < 0 or annual_rate_of_occurrence < 0:
        raise ValueError("ALE inputs must be non-negative")
    return round(single_loss_expectancy * annual_rate_of_occurrence, 2)


def rosi(ale_before: float, ale_after: float, security_cost: float) -> float:
    if min(ale_before, ale_after, security_cost) < 0:
        raise ValueError("ROSI inputs must be non-negative")
    if security_cost == 0:
        raise ValueError("Security cost must be greater than zero")
    return round(((ale_before - ale_after - security_cost) / security_cost) * 100, 2)
