def runStep(String cmd) {
    if (isUnix()) {
        sh cmd
    } else {
        bat cmd
    }
}

pipeline {
    agent any

    parameters {
        choice(
            name: 'SONAR_SCANNER_MODE',
            choices: ['maven', 'cli'],
            description: 'Run SonarQube via Maven sonar:sonar plugin or standalone sonar-scanner CLI'
        )
        booleanParam(
            name: 'WAIT_FOR_QUALITY_GATE',
            defaultValue: true,
            description: 'Enforce SonarQube Quality Gate before packaging and publishing'
        )
        booleanParam(
            name: 'PUBLISH_TO_ARTIFACTORY',
            defaultValue: true,
            description: 'Publish packaged JAR artifact to JFrog Artifactory'
        )
    }

    environment {
        SONARQUBE_ENV     = 'SonarQube'
        ARTIFACTORY_URL   = 'http://localhost:8081/artifactory'
        ARTIFACTORY_CREDS = credentials('artifactory-credentials')
        ARTIFACTORY_USER     = "${ARTIFACTORY_CREDS_USR}"
        ARTIFACTORY_PASSWORD = "${ARTIFACTORY_CREDS_PSW}"
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '15'))
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build & Compile') {
            steps {
                runStep('mvn clean test-compile')
            }
        }

        stage('JUnit Tests & Coverage') {
            steps {
                runStep('mvn test')
            }
            post {
                always {
                    junit allowEmptyResults: false, testResults: '**/target/surefire-reports/*.xml'
                }
            }
        }

        stage('SonarQube Quality Analysis') {
            steps {
                withSonarQubeEnv("${env.SONARQUBE_ENV}") {
                    script {
                        if (params.SONAR_SCANNER_MODE == 'cli') {
                            runStep('sonar-scanner')
                        } else {
                            runStep('mvn sonar:sonar')
                        }
                    }
                }
            }
        }

        stage('SonarQube Quality Gate') {
            when {
                expression { return params.WAIT_FOR_QUALITY_GATE }
            }
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Package Application Artifact') {
            steps {
                runStep('mvn package -DskipTests')
                archiveArtifacts artifacts: 'target/*.jar', fingerprint: true
            }
        }

        stage('Publish Artifact to Artifactory') {
            when {
                expression { return params.PUBLISH_TO_ARTIFACTORY }
            }
            steps {
                runStep("mvn deploy -DskipTests -s devops/artifactory/settings.xml -Dartifactory.url=${env.ARTIFACTORY_URL}")
            }
        }
    }

    post {
        success {
            echo "3PigeonAI Spring Boot build, JUnit tests, SonarQube check, and Artifactory publish succeeded."
        }
        failure {
            echo "Pipeline failed. Inspect JUnit reports, SonarQube Quality Gate, or Artifactory logs."
        }
    }
}
