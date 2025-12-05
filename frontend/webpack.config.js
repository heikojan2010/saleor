const path = require("path");
const MiniCssExtractPlugin = require("mini-css-extract-plugin");
const BundleTracker = require("webpack-bundle-tracker");

module.exports = {
  context: __dirname,
  entry: "./assets/js/index",
  output: {
    path: path.resolve(__dirname, "assets/webpack_bundles/"),
    // For production, use relative path. For dev, webpack-dev-server handles it
    publicPath: process.env.NODE_ENV === 'production'
      ? "/static/webpack_bundles/"
      : "http://localhost:3030/webpack_bundles/",
    filename: "[name]-[contenthash].js",
  },
  devtool: "source-map",
  devServer: {
    hot: true,
    historyApiFallback: true,
    host: "0.0.0.0",
    port: 3030,
    // Allow CORS requests from any origin for development
    headers: { "Access-Control-Allow-Origin": "*" },
  },

  plugins: [
    new BundleTracker({ path: __dirname, filename: "webpack-stats.json" }),
    new MiniCssExtractPlugin(),
  ],

  module: {
    rules: [
      {
        test: /\.(js|jsx|tsx|ts)$/i,
        exclude: /node_modules/,
        use: {
          loader: "babel-loader",
        },
      },
      {
        test: /\.css$/i,
        use: [
          MiniCssExtractPlugin.loader,
          {
            loader: "css-loader",
            options: {
              modules: {
                auto: true,
                namedExport: false,
              },
              importLoaders: 1,
            },
          },
          "postcss-loader",
        ],
      },
    ],
  },

  resolve: {
    extensions: [".js", ".ts", ".jsx", ".tsx"],
    alias: {
      "@": path.resolve(__dirname, "assets/js"),
      react: path.resolve("./node_modules/react"),
    },
  },
};
