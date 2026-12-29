uint64_t predictive_lane_forecast(uint64_t load_history[4]) {
  uint64_t sum = load_history[0] + load_history[1] + load_history[2] + load_history[3];
  return (sum * 3) / 4;
}
