import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';
import {body, display} from './theme';

// Adsworm brand type: DM Sans for captions and labels, Bebas Neue for the big keyword button.
loadFont({family: body, url: staticFile('fonts/DMSans-Variable.woff2'), weight: '100 1000'});
loadFont({family: display, url: staticFile('fonts/BebasNeue-Regular.woff2'), weight: '400'});
