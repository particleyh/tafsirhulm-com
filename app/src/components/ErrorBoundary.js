import React from "react";
import { View, Text, TouchableOpacity, StyleSheet } from "react-native";
import { colors, radius, spacing } from "../theme";

/** Shows a way back when a screen breaks, where the app would otherwise close. */
export default class ErrorBoundary extends React.Component {
  state = { broken: false };

  static getDerivedStateFromError() {
    return { broken: true };
  }

  render() {
    if (!this.state.broken) return this.props.children;
    return (
      <View style={styles.wrap}>
        <Text style={styles.title}>حدث خطأ غير متوقع</Text>
        <TouchableOpacity
          style={styles.button}
          onPress={() => this.setState({ broken: false })}
        >
          <Text style={styles.buttonText}>العودة للبداية</Text>
        </TouchableOpacity>
      </View>
    );
  }
}

const styles = StyleSheet.create({
  wrap: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    padding: spacing.xl,
    backgroundColor: colors.bg1,
  },
  title: {
    color: colors.gold3,
    fontSize: 18,
    fontWeight: "800",
    marginBottom: spacing.lg,
  },
  button: {
    backgroundColor: colors.gold,
    borderRadius: radius.pill,
    paddingVertical: 15,
    paddingHorizontal: 36,
  },
  buttonText: { color: "#1A1405", fontWeight: "800", fontSize: 15.5 },
});
