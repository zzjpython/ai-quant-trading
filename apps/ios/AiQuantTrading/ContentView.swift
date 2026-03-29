import SwiftUI

struct ContentView: View {
    @EnvironmentObject var authService: AuthService
    @State private var selectedTab = 0
    
    var body: some View {
        Group {
            if authService.isAuthenticated {
                mainView
            } else {
                LoginView()
            }
        }
        .animation(.easeInOut, value: authService.isAuthenticated)
    }
    
    private var mainView: some View {
        TabView(selection: $selectedTab) {
            // 市场页面
            MarketView()
                .tabItem {
                    Label("市场", systemImage: "chart.line.uptrend.xyaxis")
                }
                .tag(0)
            
            // 交易页面
            TradingView()
                .tabItem {
                    Label("交易", systemImage: "arrow.left.arrow.right")
                }
                .tag(1)
            
            // 策略页面
            StrategiesView()
                .tabItem {
                    Label("策略", systemImage: "brain")
                }
                .tag(2)
            
            // 投资组合页面
            PortfolioView()
                .tabItem {
                    Label("组合", systemImage: "briefcase")
                }
                .tag(3)
            
            // 设置页面
            SettingsView()
                .tabItem {
                    Label("设置", systemImage: "gear")
                }
                .tag(4)
        }
        .accentColor(.blue)
    }
}

// 预览
struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
            .environmentObject(AuthService())
            .environmentObject(MarketService())
            .environmentObject(PortfolioService())
    }
}