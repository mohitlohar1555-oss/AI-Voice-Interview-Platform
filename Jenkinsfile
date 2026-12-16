pipeline {
  agent any
  environment {
    IMAGE_NAME = 'ai-interviewpro'
    IMAGE_TAG = "${BUILD_NUMBER}"
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Build') { steps { sh 'docker build -t $IMAGE_NAME:$IMAGE_TAG .' } }
    stage('Smoke Test') {
      steps {
        sh '''
          docker run -d --name interviewpro-test -p 18000:8000 -e AI_MODE=demo $IMAGE_NAME:$IMAGE_TAG
          sleep 5
          curl --fail http://localhost:18000/health
          docker rm -f interviewpro-test
        '''
      }
    }
  }
  post { always { sh 'docker rm -f interviewpro-test >/dev/null 2>&1 || true' } }
}
