// English Unlocked cartoon engine (cartoon-3d-short skill). three.js needs WebGL in headless Chrome: --gl angle.
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setChromiumOpenGlRenderer("angle");
Config.setConcurrency(2);
