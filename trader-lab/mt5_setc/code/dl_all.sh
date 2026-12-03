for p in SPXUSD XAUUSD EURUSD GBPUSD AUDUSD NZDUSD USDJPY USDCAD USDCHF; do
 for y in 2024 2025; do bash code/hd.sh $p $y; sleep 1; done
 for m in 1 2 3 4 5 6 7 8 9 10 11; do bash code/hd.sh $p 2026 $m; sleep 1; done
done
echo DONE
