from datetime import datetime

# def calculate_step_data(raw_data: dict, ticker: str) -> list[dict]:
def calculate_new_step_value(last_step: int, last_step_price: float, current_price: float):
    new_step: int = last_step
    new_step_price = last_step_price
    price_diff: float = round(current_price - last_step_price, 2)
    percentage_move = round((price_diff / last_step_price) * 100, 2)
    if percentage_move >= 5.00 or percentage_move <= -5.00:
        step_modifier = 0
        if percentage_move >= 5.00:
            while percentage_move >= 5.00:
                step_modifier += 1
                percentage_move -= 5.00
        elif percentage_move <= -5.00:
            while percentage_move <= -5.00:
                step_modifier -= 1
                percentage_move += 5.00
        new_step_price *= 1 + (0.05 * step_modifier)
        new_step += step_modifier

    return new_step, new_step_price