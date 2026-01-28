# Example: Fetch and analyze U.S. GDP data using the BEA API (R version)
#
# This script demonstrates how to:
# 1. Connect to the BEA API using bea.R
# 2. Retrieve GDP data
# 3. Process and analyze the data
# 4. Create visualizations using ggplot2

# Load required libraries
library(bea.R)
library(ggplot2)
library(dplyr)
library(tidyr)

# Load API key from environment
beaKey <- Sys.getenv('BEA_API_KEY')

if (beaKey == "") {
  stop("Error: BEA_API_KEY not found in environment variables\n",
       "Add to .Renviron: BEA_API_KEY=your-key-here")
}

#' Fetch GDP data from BEA API
#'
#' @param years Character string of years (e.g., "2020,2021,2022") or "X" for all
#' @return Data frame with GDP data
get_gdp_data <- function(years = "2020,2021,2022,2023,2024") {
  cat("Fetching GDP data for years:", years, "\n")

  specs <- list(
    'UserID' = beaKey,
    'Method' = 'GetData',
    'datasetname' = 'NIPA',
    'TableName' = 'T10101',  # GDP Summary table
    'Frequency' = 'Q',        # Quarterly data
    'Year' = years,
    'ResultFormat' = 'json'
  )

  data <- beaGet(specs, asWide = FALSE)
  return(data)
}

#' Analyze GDP data
#'
#' @param df Data frame with GDP data
#' @return Data frame with GDP metrics
analyze_gdp <- function(df) {
  # Filter for main GDP line (Line 1)
  gdp <- df %>%
    filter(LineNumber == "1") %>%
    arrange(TimePeriod) %>%
    mutate(
      DataValue = as.numeric(DataValue),
      QoQ_Growth = (DataValue / lag(DataValue) - 1) * 100
    )

  cat("\n=== GDP Summary Statistics ===\n")
  cat("Latest Quarter:", tail(gdp$TimePeriod, 1), "\n")
  cat(sprintf("Latest GDP: $%.1f billion\n", tail(gdp$DataValue, 1)))
  cat(sprintf("Latest QoQ Growth: %.2f%%\n", tail(gdp$QoQ_Growth, 1)))
  cat(sprintf("\nAverage GDP: $%.1f billion\n", mean(gdp$DataValue, na.rm = TRUE)))
  cat(sprintf("Min GDP: $%.1f billion\n", min(gdp$DataValue, na.rm = TRUE)))
  cat(sprintf("Max GDP: $%.1f billion\n", max(gdp$DataValue, na.rm = TRUE)))

  return(gdp)
}

#' Create GDP visualizations
#'
#' @param gdp Data frame with GDP data
visualize_gdp <- function(gdp) {
  # Plot 1: GDP Level
  p1 <- ggplot(gdp, aes(x = TimePeriod, y = DataValue, group = 1)) +
    geom_line(color = "#1f77b4", size = 1.2) +
    geom_point(color = "#1f77b4", size = 2) +
    labs(
      title = "U.S. Gross Domestic Product (Quarterly)",
      x = "Quarter",
      y = "GDP (Billions of Dollars)"
    ) +
    theme_minimal(base_size = 12) +
    theme(
      plot.title = element_text(face = "bold", size = 16),
      axis.text.x = element_text(angle = 45, hjust = 1),
      panel.grid.minor = element_blank()
    ) +
    scale_y_continuous(labels = scales::comma)

  # Plot 2: Quarter-over-Quarter Growth Rate
  growth_data <- gdp %>% filter(!is.na(QoQ_Growth))

  p2 <- ggplot(growth_data, aes(x = TimePeriod, y = QoQ_Growth,
                                  fill = QoQ_Growth >= 0, group = 1)) +
    geom_col(alpha = 0.7) +
    geom_hline(yintercept = 0, color = "black", size = 0.5) +
    scale_fill_manual(values = c("TRUE" = "green", "FALSE" = "red"), guide = "none") +
    labs(
      title = "Quarter-over-Quarter GDP Growth Rate",
      x = "Quarter",
      y = "Growth Rate (%)"
    ) +
    theme_minimal(base_size = 12) +
    theme(
      plot.title = element_text(face = "bold", size = 16),
      axis.text.x = element_text(angle = 45, hjust = 1),
      panel.grid.minor = element_blank()
    )

  # Combine plots
  combined_plot <- gridExtra::grid.arrange(p1, p2, ncol = 1)

  # Save
  ggsave("gdp_analysis.png", combined_plot, width = 14, height = 10, dpi = 300)
  cat("\n=== Visualization saved as 'gdp_analysis.png' ===\n")

  return(list(level_plot = p1, growth_plot = p2))
}

#' Main execution function
main <- function() {
  cat("=== BEA GDP Data Analysis Example (R) ===\n\n")

  # Fetch data
  df <- get_gdp_data()
  cat("Retrieved", nrow(df), "data points\n")

  # Analyze
  gdp <- analyze_gdp(df)

  # Visualize
  plots <- visualize_gdp(gdp)

  # Save to CSV
  output_file <- "gdp_data.csv"
  write.csv(gdp, output_file, row.names = FALSE)
  cat(sprintf("\n=== Data saved to '%s' ===\n", output_file))

  return(gdp)
}

# Run if script is executed directly
if (!interactive()) {
  gdp_data <- main()
}
