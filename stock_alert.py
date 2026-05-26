import FinanceDataReader as fdr
import pandas as pd
import requests
import time
import os

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

stocks = fdr.StockListing('KOSPI')

result = []

print("검색 시작...")

for idx, row in stocks.iterrows():

    try:
        code = row['Code']
        name = row['Name']

        df = fdr.DataReader(code)

        if len(df) < 25:
            continue

        recent = df.tail(4)

        close1 = recent['Close'].iloc[-4]
        close2 = recent['Close'].iloc[-3]
        close3 = recent['Close'].iloc[-2]
        close4 = recent['Close'].iloc[-1]

        # 최근 3일 연속 상승
        if close1 < close2 < close3 < close4:

            rise_rate = ((close4 - close1) / close1) * 100

            # 최근 3일 상승률 3~10%
            if rise_rate < 3 or rise_rate > 10:
                continue

            # 거래량 조건
            avg_volume = df.tail(20)['Volume'].mean()
            today_volume = recent['Volume'].iloc[-1]

            if today_volume < avg_volume * 1.5:
                continue

            # 20일선 위
            ma20 = df.tail(20)['Close'].mean()

            if close4 < ma20:
                continue

            # 변동성 제한
            high = recent['High'].iloc[-1]
            low = recent['Low'].iloc[-1]

            volatility = ((high - low) / low) * 100

            if volatility > 15:
                continue

            result.append({
                "종목명": name,
                "현재가": close4,
                "3일상승률": round(rise_rate, 2)
            })

        time.sleep(0.01)

    except:
        continue

result_df = pd.DataFrame(result)

if result_df.empty:

    message = "📉 오늘 조건에 맞는 종목 없음"

else:

    top10 = result_df.sort_values(
        by="3일상승률",
        ascending=False
    ).head(10)

    message = "📈 오늘의 3일 연속 상승 TOP10\n\n"

    for idx, row in top10.iterrows():

        message += (
            f"{idx+1}. {row['종목명']}\n"
            f"현재가: {format(int(row['현재가']), ',')}원\n"
            f"3일상승률: {row['3일상승률']}%\n\n"
        )

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

response = requests.get(url, params={
    "chat_id": CHAT_ID,
    "text": message
})

print(response.json())
print("텔레그램 전송 완료")
