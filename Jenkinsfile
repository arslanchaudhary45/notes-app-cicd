// Jenkins Declarative Pipeline for the Notes web app (CSC336 Assignment 3).
// Five stages: Linting, Build, Containerized Deployment, Selenium Testing,
// Email Notification (in post/always, so it runs for success AND failure).
// Triggered automatically by the GitHub webhook on every push to main.
// Plugins required: Git, Pipeline, Docker Pipeline, JUnit, Email Extension.
// Jenkins runs on the AWS EC2 instance (54.234.113.50:8080); the app is
// deployed on the same instance and served on port 8081.
pipeline {
    agent any

    triggers {
        githubPush()
    }

    environment {
        IMAGE_NAME = 'arslan45/notes-app'
        IMAGE_TAG = 'latest'
        APP_URL = 'http://54.234.113.50:8081'
        NOTIFY_EMAIL = 'arslannasir045@gmail.com'
    }

    stages {
        stage('Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/arslanchaudhary45/notes-app-cicd.git'
            }
        }

        stage('Code Linting') {
            steps {
                sh 'docker run --rm -v "$WORKSPACE":/app -w /app python:3.12-slim sh -c "pip install --quiet flake8 && flake8 application.py tests/ --output-file=flake8-report.txt"'
                sh 'cat flake8-report.txt'
            }
        }

        stage('Code Build') {
            steps {
                sh 'docker build -t $IMAGE_NAME:$IMAGE_TAG .'
                sh 'docker build -t notesapp-tests:$IMAGE_TAG ./tests'
            }
        }

        stage('Containerized Deployment') {
            steps {
                // Database credentials are never committed to Git: they come
                // from the Jenkins credential 'db-credentials' and are written
                // into the secrets files the Compose file mounts, just for
                // this run.
                withCredentials([usernamePassword(credentialsId: 'db-credentials', usernameVariable: 'DB_USER', passwordVariable: 'DB_PASSWORD')]) {
                    sh '''
                        mkdir -p secrets
                        printf '%s' "$DB_USER" > secrets/db_user.txt
                        printf '%s' "$DB_PASSWORD" > secrets/db_password.txt
                        docker compose up -d --build
                        docker compose ps
                        sleep 10 && curl -f $APP_URL/health
                    '''
                }
            }
        }

        stage('Selenium Testing') {
            steps {
                sh 'docker compose --profile testing run --rm tests'
            }
        }
    }

    post {
        always {
            junit testResults: 'test-reports/report.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'test-reports/*.xml, flake8-report.txt', allowEmptyArchive: true
            emailext(
                subject: "Jenkins Build #${env.BUILD_NUMBER} - ${currentBuild.currentResult}: Notes App CI/CD",
                body: """Build: #${env.BUILD_NUMBER}
Status: ${currentBuild.currentResult}
Jenkins build URL: ${env.BUILD_URL}
Application URL: ${env.APP_URL}
The Selenium test report (report.xml) is attached.""",
                to: "${env.NOTIFY_EMAIL}",
                attachmentsPattern: 'test-reports/report.xml'
            )
        }
    }
}
