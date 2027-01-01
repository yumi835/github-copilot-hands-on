import pandas as pd
import requests
import streamlit as st

API_URL = "https://api.open-meteo.com/v1/forecast"
CITY_COORDINATES = {
    "東京": (35.6762, 139.6503),
    "大阪": (34.6937, 135.5023),
    "福岡": (33.5902, 130.4017),
    "札幌": (43.0618, 141.3545),
    "名古屋": (35.1815, 136.9066),
    "岡山": (34.6551, 133.9195),
    "沖縄": (26.2124, 127.6809),
}

WEATHER_INFO = {
    0: ("☀️ 快晴", "晴れ"),
    1: ("🌤️ 晴れ", "晴れ"),
    2: ("⛅ 晴れ時々曇り", "曇り"),
    3: ("☁️ 曇り", "曇り"),
    45: ("🌫️ 霧", "曇り"),
    48: ("🌫️ 着氷性の霧", "曇り"),
    51: ("🌦️ 弱い霧雨", "雨"),
    53: ("🌦️ 霧雨", "雨"),
    55: ("🌧️ 強い霧雨", "雨"),
    56: ("🌧️ 弱い着氷性の霧雨", "雨"),
    57: ("🌧️ 強い着氷性の霧雨", "雨"),
    61: ("🌧️ 弱い雨", "雨"),
    63: ("🌧️ 雨", "雨"),
    65: ("🌧️ 強い雨", "雨"),
    66: ("🌧️ 弱い着氷性の雨", "雨"),
    67: ("🌧️ 強い着氷性の雨", "雨"),
    71: ("🌨️ 弱い雪", "雪"),
    73: ("🌨️ 雪", "雪"),
    75: ("❄️ 強い雪", "雪"),
    77: ("❄️ 雪あられ", "雪"),
    80: ("🌦️ 弱いにわか雨", "雨"),
    81: ("🌧️ にわか雨", "雨"),
    82: ("🌧️ 強いにわか雨", "雨"),
    85: ("🌨️ 弱いにわか雪", "雪"),
    86: ("❄️ 強いにわか雪", "雪"),
    95: ("⛈️ 雷雨", "雨"),
    96: ("⛈️ 雹を伴う雷雨", "雨"),
    99: ("⛈️ 強い雹を伴う雷雨", "雨"),
}


@st.cache_data(ttl=3600)
def _fetch_forecast(city: str) -> pd.DataFrame:
    latitude, longitude = CITY_COORDINATES[city]
    response = requests.get(
        API_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "daily": [
                "weather_code",
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_probability_max",
                "wind_speed_10m_max",
            ],
            "timezone": "Asia/Tokyo",
            "forecast_days": 7,
        },
        timeout=5,
    )
    response.raise_for_status()
    daily = response.json()["daily"]
    weather_info = [
        WEATHER_INFO.get(code, ("天気情報なし", "その他"))
        for code in daily["weather_code"]
    ]

    return pd.DataFrame(
        {
            "日付": daily["time"],
            "天気の分類": [category for _, category in weather_info],
            "天気": [description for description, _ in weather_info],
            "最高気温(℃)": daily["temperature_2m_max"],
            "最低気温（℃）": daily["temperature_2m_min"],
            "降水確率 (%)": daily["precipitation_probability_max"],
            "最大風速 (km/h)": daily["wind_speed_10m_max"],
        }
    )


def fetch_forecast(city: str) -> pd.DataFrame:
    try:
        return _fetch_forecast(city)
    except requests.RequestException as error:
        forecast = pd.DataFrame(
            {
                "日付": pd.date_range(
                    start=pd.Timestamp.now(tz="Asia/Tokyo").date(),
                    periods=7,
                ).strftime("%Y-%m-%d"),
                "天気": ["晴れ", "晴れ時々曇り", "曇り", "晴れ", "雨", "曇り", "晴れ"],
                "最高気温(℃)": [12, 13, 14, 12, 15, 16, 14],
                "最低気温（℃）": [5, 6, 7, 4, 8, 9, 6],
            }
        )
        forecast.attrs["fallback_reason"] = str(error)
        return forecast


city_options = list(CITY_COORDINATES)
selected_city = st.session_state.get("city", city_options[0])
if selected_city not in CITY_COORDINATES:
    selected_city = city_options[0]


def update_page_title() -> None:
    st.session_state["page_title_city"] = st.session_state["city"]


page_title_city = st.session_state.get("page_title_city", selected_city)
st.set_page_config(page_title=f"{page_title_city}の週間天気予報", page_icon="🌤️")
city = st.selectbox(
    "都市を選択してください",
    city_options,
    index=city_options.index(selected_city),
    key="city",
    on_change=update_page_title,
)
st.title(f"⛅ {city}の週間天気予報")
st.caption("予報データ: Open-Meteo")

try:
    forecast = fetch_forecast(city)
    if "fallback_reason" in forecast.attrs:
        st.warning(
            "天気予報を取得できなかったため、画面確認用のダミーデータを表示しています。"
            f" ({forecast.attrs['fallback_reason']})"
        )
    st.dataframe(forecast, use_container_width=True, hide_index=True)
    st.line_chart(
        forecast,
        x="日付",
        y=["最高気温(℃)", "最低気温（℃）"],
        y_label="気温 (°C)",
    )
except (requests.RequestException, ValueError, KeyError) as error:
    st.error(f"天気予報を取得できませんでした: {error}")