double cios_paper_sar(double price, double *sar, double accel, int longpos) {
  if (longpos) *sar = *sar + accel * (price - *sar);
  else *sar = *sar - accel * (*sar - price);
  if ((longpos && price < *sar) || (!longpos && price > *sar)) *sar = price;
  return *sar;
}
