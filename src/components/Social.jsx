import { useContext } from 'react';
import { SocialIcon, register } from 'react-social-icons';
import { ThemeContext } from 'styled-components';
import data from '../profile/social.json';
import { trackEvent } from '../utils/analytics';

// react-social-icons has no Steam icon; this is the Simple Icons Steam logo
// scaled into the library's 64x64 frame (glyph spans 16-48, like GitHub's).
// Library paths start with the full square so the glyph is cut out of it.
register('steam', {
  color: '#171a21',
  path: 'M0 0v64h64V0zM31.972 16C23.571 16 16.681 22.48 16.029 30.716l8.576 3.544c.727-.495 1.604-.787 2.549-.787.084 0 .167.005.251.008l3.815-5.523V27.88c0-3.327 2.704-6.032 6.032-6.032 3.325 0 6.032 2.708 6.032 6.036s-2.707 6.033-6.032 6.033h-.14l-5.435 3.881c0 .069.005.14.005.212 0 2.5-2.02 4.528-4.52 4.528-2.18 0-4.021-1.564-4.441-3.636L16.581 36.36C18.483 43.076 24.648 48 31.972 48c8.836 0 15.999-7.164 15.999-16S40.807 16 31.972 16zM26.053 40.28l-1.964-.813c.349.724.952 1.332 1.752 1.667 1.729.719 3.724-.101 4.443-1.833.351-.84.352-1.759.007-2.599s-1-1.495-1.836-1.844c-.832-.347-1.72-.332-2.504-.04l2.031.84c1.275.533 1.879 2 1.345 3.273-.529 1.276-1.996 1.88-3.272 1.349H26.053zm15.22-12.404c0-2.216-1.804-4.02-4.02-4.02-2.22 0-4.02 1.804-4.02 4.02 0 2.22 1.8 4.02 4.02 4.02 2.217 0 4.02-1.8 4.02-4.02zm-7.031-.007c0-1.669 1.351-3.021 3.02-3.021 1.665 0 3.021 1.352 3.021 3.021 0 1.668-1.356 3.02-3.021 3.02-1.671 0-3.02-1.352-3.02-3.02z',
});

const styles = {
  iconStyle: {
    marginLeft: 10,
    marginRight: 10,
    marginBottom: 10,
  },
};

function Social() {
  const theme = useContext(ThemeContext);

  return (
    <div className="social">
      {data.social.map((social) => (
        <SocialIcon
          key={social.network}
          style={styles.iconStyle}
          url={social.href}
          network={social.network}
          bgColor={theme.socialIconBgColor}
          fgColor={theme.background}
          target="_blank"
          rel="noopener noreferrer"
          onClick={() => trackEvent('social_click', {
            social_network: social.network,
            link_url: social.href,
          })}
        />
      ))}
    </div>
  );
}

export default Social;
