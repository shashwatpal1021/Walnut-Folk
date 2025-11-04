import { ChakraProvider, Box, Text, Button, extendTheme } from '@chakra-ui/react';
import { mode } from '@chakra-ui/theme-tools';
import { ColorModeScript } from '@chakra-ui/react';

// Create a theme instance
const theme = extendTheme({
  styles: {
    global: (props) => ({
      body: {
        bg: mode('gray.50', 'gray.800')(props),
      },
    }),
  },
});

function App() {
  return (
    <ChakraProvider theme={theme}>
      <ColorModeScript initialColorMode={theme.config.initialColorMode} />
      <Box p={8} minH="100vh">
        <Text fontSize="2xl" fontWeight="bold" mb={4}>Hello, Walnut!</Text>
        <Text mb={4}>If you can see this, the frontend is working!</Text>
        <Button colorScheme="blue">Test Button</Button>
      </Box>
    </ChakraProvider>
  );
}

export default App;
