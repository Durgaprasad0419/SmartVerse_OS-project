from app.schemas.dashboard import WidgetLibraryItem


WIDGET_LIBRARY: list[WidgetLibraryItem] = [
    WidgetLibraryItem(key="toggle_switch", display_name="Toggle Switch", category="control", compatible_data_types=["boolean"], default_size={"w": 3, "h": 2}, supports_control=True, supports_realtime=True),
    WidgetLibraryItem(key="button", display_name="Button", category="control", compatible_data_types=["action"], default_size={"w": 3, "h": 2}, supports_control=True, supports_realtime=True),
    WidgetLibraryItem(key="gauge", display_name="Gauge", category="visualization", compatible_data_types=["number"], default_size={"w": 4, "h": 3}, supports_control=False, supports_realtime=True),
    WidgetLibraryItem(key="line_chart", display_name="Line Chart", category="visualization", compatible_data_types=["number", "timeseries"], default_size={"w": 6, "h": 4}, supports_control=False, supports_realtime=True),
    WidgetLibraryItem(key="bar_chart", display_name="Bar Chart", category="visualization", compatible_data_types=["number", "category"], default_size={"w": 6, "h": 4}, supports_control=False, supports_realtime=True),
    WidgetLibraryItem(key="servo_slider", display_name="Servo Slider", category="control", compatible_data_types=["angle"], default_size={"w": 5, "h": 2}, supports_control=True, supports_realtime=True),
    WidgetLibraryItem(key="rgb_color_picker", display_name="RGB Color Picker", category="control", compatible_data_types=["color"], default_size={"w": 4, "h": 3}, supports_control=True, supports_realtime=True),
    WidgetLibraryItem(key="lock_unlock", display_name="Lock/Unlock", category="security", compatible_data_types=["lock_state"], default_size={"w": 4, "h": 3}, supports_control=True, supports_realtime=True),
    WidgetLibraryItem(key="status_badge", display_name="Status Badge", category="status", compatible_data_types=["boolean", "enum", "online_status"], default_size={"w": 3, "h": 2}, supports_control=False, supports_realtime=True),
    WidgetLibraryItem(key="numeric_card", display_name="Numeric Card", category="visualization", compatible_data_types=["number"], default_size={"w": 3, "h": 2}, supports_control=False, supports_realtime=True),
    WidgetLibraryItem(key="camera", display_name="Camera", category="media", compatible_data_types=["image", "video"], default_size={"w": 8, "h": 5}, supports_control=False, supports_realtime=True),
    WidgetLibraryItem(key="map", display_name="Map", category="location", compatible_data_types=["location"], default_size={"w": 8, "h": 5}, supports_control=False, supports_realtime=True),
]


def list_widgets() -> list[WidgetLibraryItem]:
    return WIDGET_LIBRARY


def widget_exists(widget_key: str) -> bool:
    return any(widget.key == widget_key for widget in WIDGET_LIBRARY)


def default_size(widget_key: str) -> tuple[int, int]:
    for widget in WIDGET_LIBRARY:
        if widget.key == widget_key:
            return int(widget.default_size["w"]), int(widget.default_size["h"])
    return 4, 3
