#define ADX_TREND_THRESHOLD 25

static int
adx_above_threshold(int adx)
{
	return adx >= ADX_TREND_THRESHOLD;
}
