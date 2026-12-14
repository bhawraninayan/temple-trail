import {Config} from '@remotion/cli/config';
import path from 'path';
Config.overrideWebpackConfig((c) => ({...c, resolve: {...c.resolve, alias: {...(c.resolve?.alias ?? {}), '@': path.resolve(process.cwd())}}}));
