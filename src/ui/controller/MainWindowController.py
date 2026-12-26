class MainWindowController:

    def __init__(self, window, weather_service):
        self.window = window
        self.weather_service = weather_service

    def update_location(self, location):
        self.window.locationLabel.setText(location)

