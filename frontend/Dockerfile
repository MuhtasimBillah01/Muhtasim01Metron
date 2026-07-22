FROM node:20-alpine

WORKDIR /app

# Copy package definition files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm install

# Copy the rest of the application code
COPY . .

# Expose the Vite dev server port
EXPOSE 5173

# Command to start the development server bound to all interfaces
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
