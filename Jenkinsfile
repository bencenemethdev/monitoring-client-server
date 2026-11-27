pipeline {
    agent any

    options {
        timestamps()
    }

    stages {
        stage('Install dependencies') {
            steps {
                script {
                    if (isUnix()) {
                        sh 'python3 -c "import sys; assert sys.version_info >= (3, 12), sys.version"'
                        sh 'python3 -m venv .jenkins-venv'
                        sh '.jenkins-venv/bin/python -m pip install --upgrade pip'
                        sh '.jenkins-venv/bin/python -m pip install -r requirements.txt'
                    } else {
                        bat 'py -3.13 -m venv .jenkins-venv'
                        bat '.jenkins-venv\\Scripts\\python.exe -m pip install --upgrade pip'
                        bat '.jenkins-venv\\Scripts\\python.exe -m pip install -r requirements.txt'
                    }
                }
            }
        }

        stage('Run tests') {
            steps {
                script {
                    if (isUnix()) {
                        sh '.jenkins-venv/bin/python -m pytest -q --junitxml=test-results.xml'
                    } else {
                        bat '.jenkins-venv\\Scripts\\python.exe -m pytest -q --junitxml=test-results.xml'
                    }
                }
            }
            post {
                always {
                    junit testResults: 'test-results.xml', allowEmptyResults: true
                }
            }
        }
    }
}
